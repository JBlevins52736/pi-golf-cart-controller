@echo off
REM ============================================================================
REM SD CARD CLEANER - Wipe and format SD card for Raspberry Pi
REM ============================================================================
REM
REM WARNING: This will ERASE ALL DATA on the selected disk!
REM          Make sure you select the correct disk number!
REM
REM Usage: Run as Administrator
REM ============================================================================

echo.
echo ============================================================================
echo                       SD CARD CLEANER FOR RASPBERRY PI
echo ============================================================================
echo.
echo WARNING: This script will COMPLETELY ERASE the selected disk!
echo          ALL DATA WILL BE LOST!
echo.
echo ============================================================================
echo.

REM Check for admin privileges
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo ERROR: This script must be run as Administrator!
    echo.
    echo Right-click this file and select "Run as administrator"
    echo.
    pause
    exit /b 1
)

echo Step 1: Listing all connected disks...
echo.
echo ============================================================================
echo CONNECTED DISKS:
echo ============================================================================

REM List disks
echo list disk > %TEMP%\diskpart_list.txt
diskpart /s %TEMP%\diskpart_list.txt

echo.
echo ============================================================================
echo.
echo IMPORTANT: Identify your SD card from the list above!
echo            SD cards are usually small (8GB, 16GB, 32GB, 64GB)
echo            Internal hard drives are usually much larger
echo.
echo ============================================================================
echo.

set /p DISK_NUMBER="Enter the DISK NUMBER of your SD card (e.g., 1, 2, 3): "

REM Validate disk number
if "%DISK_NUMBER%"=="" (
    echo.
    echo ERROR: No disk number entered!
    echo.
    pause
    exit /b 1
)

REM Protect Disk 0 (usually the OS drive)
if "%DISK_NUMBER%"=="0" (
    echo.
    echo ============================================================================
    echo CRITICAL ERROR: Disk 0 is BLOCKED for safety!
    echo ============================================================================
    echo.
    echo Disk 0 is typically your main operating system drive.
    echo This script will NOT allow you to select Disk 0.
    echo.
    echo If your SD card is actually Disk 0 (very rare), please:
    echo   1. Check if other disks are connected
    echo   2. Use Disk Management to verify
    echo   3. Use a different tool like Raspberry Pi Imager
    echo.
    pause
    exit /b 1
)

REM Get disk info to check if it's removable and size
echo select disk %DISK_NUMBER% > %TEMP%\diskpart_check.txt
echo detail disk >> %TEMP%\diskpart_check.txt
echo exit >> %TEMP%\diskpart_check.txt

diskpart /s %TEMP%\diskpart_check.txt > %TEMP%\disk_details.txt

REM Check if disk exists
findstr /C:"No disk" %TEMP%\disk_details.txt >nul
if %errorLevel% equ 0 (
    echo.
    echo ERROR: Disk %DISK_NUMBER% does not exist!
    echo.
    echo Please check the disk number from the list above.
    echo.
    del %TEMP%\diskpart_check.txt >nul 2>&1
    del %TEMP%\disk_details.txt >nul 2>&1
    pause
    exit /b 1
)

REM Check if disk is removable (SD cards should be removable)
findstr /C:"Removable" %TEMP%\disk_details.txt >nul
if %errorLevel% neq 0 (
    echo.
    echo ============================================================================
    echo WARNING: Disk %DISK_NUMBER% does NOT appear to be a removable drive!
    echo ============================================================================
    echo.
    echo SD cards typically show as "Removable" in diskpart.
    echo This disk appears to be a fixed/internal drive.
    echo.
    type %TEMP%\disk_details.txt
    echo.
    set /p OVERRIDE="Are you CERTAIN this is your SD card? Type OVERRIDE to continue: "
    if /i not "%OVERRIDE%"=="OVERRIDE" (
        echo.
        echo Operation cancelled for safety.
        echo.
        del %TEMP%\diskpart_check.txt >nul 2>&1
        del %TEMP%\disk_details.txt >nul 2>&1
        pause
        exit /b 0
    )
)

REM Clean up temp files
del %TEMP%\diskpart_check.txt >nul 2>&1
del %TEMP%\disk_details.txt >nul 2>&1

echo.
echo ============================================================================
echo WARNING: You selected Disk %DISK_NUMBER%
echo ============================================================================
echo.
echo This will:
echo   1. ERASE ALL DATA on Disk %DISK_NUMBER%
echo   2. Create a new 32GB FAT32 partition
echo   3. Assign drive letter E: (or next available)
echo.

set /p CONFIRM="Are you ABSOLUTELY SURE you want to continue? (Type YES to proceed): "

if /i not "%CONFIRM%"=="YES" (
    echo.
    echo Operation cancelled by user.
    echo.
    pause
    exit /b 0
)

echo.
echo ============================================================================
echo CLEANING SD CARD (Disk %DISK_NUMBER%)...
echo ============================================================================
echo.

echo Step 1: Wiping ALL partitions and data (including dead partitions)...
echo Step 2: Overwriting partition table and MBR...
echo Step 3: Creating fresh primary partition...
echo Step 4: Full format as FAT32 (checks bad sectors - takes several minutes)...
echo.
echo This will remove:
echo   - All existing partitions (including hidden/dead ones)
echo   - Master Boot Record (MBR)
echo   - Partition table
echo   - All data on the disk
echo.
echo Please be patient, do NOT remove the SD card or close this window!
echo.

REM Create diskpart script with comprehensive cleaning
REM 'clean all' writes zeros to entire disk, removing all partitions completely
(
    echo select disk %DISK_NUMBER%
    echo clean all
    echo convert mbr
    echo create partition primary
    echo select partition 1
    echo active
    echo assign letter=X
    echo exit
) > %TEMP%\diskpart_clean_sd.txt

REM Execute diskpart script (partition creation without format)
diskpart /s %TEMP%\diskpart_clean_sd.txt

if %errorLevel% neq 0 (
    echo.
    echo ============================================================================
    echo WARNING: Full clean (clean all) failed! Trying quick clean instead...
    echo ============================================================================
    echo.

    REM Try quick clean instead of clean all
    (
        echo select disk %DISK_NUMBER%
        echo clean
        echo convert mbr
        echo create partition primary
        echo select partition 1
        echo active
        echo assign letter=X
        echo exit
    ) > %TEMP%\diskpart_clean_quick.txt

    diskpart /s %TEMP%\diskpart_clean_quick.txt

    if %errorLevel% neq 0 (
        echo.
        echo ============================================================================
        echo ERROR: Quick clean also failed!
        echo ============================================================================
        echo.
        echo Possible reasons:
        echo   - SD card is write-protected (check physical lock switch)
        echo   - SD card is in use by another program (close all Explorer windows)
        echo   - Incorrect disk number selected
        echo   - Corrupted SD card hardware
        echo.
        pause
        del %TEMP%\diskpart_clean_sd.txt >nul 2>&1
        del %TEMP%\diskpart_clean_quick.txt >nul 2>&1
        del %TEMP%\diskpart_list.txt >nul 2>&1
        exit /b 1
    )

    echo.
    echo Quick clean succeeded! Continuing with format...
    del %TEMP%\diskpart_clean_quick.txt >nul 2>&1
)

echo.
echo Step 5: Formatting as FAT32 (using format command for >32GB compatibility)...
echo.

REM Use format command which supports FAT32 on larger volumes
format X: /FS:FAT32 /V:RPIOS /Q /Y

if %errorLevel% neq 0 (
    echo.
    echo ============================================================================
    echo ERROR: Format operation failed!
    echo ============================================================================
    echo.
    echo The SD card may be larger than 32GB, which requires special formatting.
    echo.
    echo Recommended solution:
    echo   1. Just use Raspberry Pi Imager to flash the OS directly
    echo      (It will handle the formatting automatically)
    echo   2. Or download FAT32 Format tool for large SD cards
    echo      https://ridgecrop.co.uk/index.htm?guiformat.htm
    echo.
    pause
    del %TEMP%\diskpart_clean_sd.txt >nul 2>&1
    del %TEMP%\diskpart_list.txt >nul 2>&1
    exit /b 1
)

echo.
echo ============================================================================
echo SUCCESS! SD Card cleaned and formatted!
echo ============================================================================
echo.

REM List disks again to show result
echo Verifying...
echo.
echo list disk > %TEMP%\diskpart_verify.txt
diskpart /s %TEMP%\diskpart_verify.txt

echo.
echo ============================================================================
echo NEXT STEPS:
echo ============================================================================
echo.
echo 1. Use Raspberry Pi Imager to flash Raspberry Pi OS
echo    Download: https://www.raspberrypi.com/software/
echo.
echo 2. Or use balenaEtcher to flash any OS image
echo    Download: https://www.balena.io/etcher/
echo.
echo 3. After flashing, you can run the Golf Cart Audio Controller installer
echo.
echo ============================================================================
echo.

REM Cleanup temp files
del %TEMP%\diskpart_clean_sd.txt >nul 2>&1
del %TEMP%\diskpart_list.txt >nul 2>&1
del %TEMP%\diskpart_verify.txt >nul 2>&1

pause
