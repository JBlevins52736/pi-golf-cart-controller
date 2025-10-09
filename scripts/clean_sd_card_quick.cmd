@echo off
REM ============================================================================
REM QUICK SD CARD CLEANER - Fast preparation for Raspberry Pi OS
REM ============================================================================
REM Optimized for SanDisk Ultra and similar modern SD cards
REM Perfect for Desktop OS initially, then headless later
REM ============================================================================

echo.
echo ============================================================================
echo          QUICK SD CARD CLEANER FOR RASPBERRY PI - DESKTOP OS
echo ============================================================================
echo.
echo This script will quickly prepare your SD card for:
echo   - Raspberry Pi OS Desktop (64-bit) - For initial testing
echo   - Later conversion to Lite/Headless - For production
echo.
echo Optimized for: SanDisk Ultra, Samsung EVO, Kingston Canvas
echo Cleaning method: FAST (30 seconds)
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
echo IDENTIFY YOUR SD CARD:
echo   - SanDisk Ultra: Usually 16GB, 32GB, 64GB, 128GB
echo   - Look for "Removable" in the Status column
echo   - SD cards are much smaller than internal drives
echo.
echo ============================================================================
echo.

set /p DISK_NUMBER="Enter the DISK NUMBER of your SD card (e.g., 1, 2, 3): "

REM Validate disk number
if "%DISK_NUMBER%"=="" (
    echo.
    echo ERROR: No disk number entered!
    pause
    exit /b 1
)

REM Protect Disk 0 (OS drive)
if "%DISK_NUMBER%"=="0" (
    echo.
    echo ============================================================================
    echo CRITICAL ERROR: Disk 0 is BLOCKED for safety!
    echo ============================================================================
    echo.
    echo Disk 0 is your main operating system drive.
    echo This script will NOT allow you to select Disk 0.
    echo.
    pause
    exit /b 1
)

REM Get disk info
echo select disk %DISK_NUMBER% > %TEMP%\diskpart_check.txt
echo detail disk >> %TEMP%\diskpart_check.txt
echo exit >> %TEMP%\diskpart_check.txt

diskpart /s %TEMP%\diskpart_check.txt > %TEMP%\disk_details.txt

REM Check if disk exists
findstr /C:"No disk" %TEMP%\disk_details.txt >nul
if %errorLevel% equ 0 (
    echo.
    echo ERROR: Disk %DISK_NUMBER% does not exist!
    echo Please check the disk number from the list above.
    pause
    del %TEMP%\diskpart_check.txt >nul 2>&1
    del %TEMP%\disk_details.txt >nul 2>&1
    exit /b 1
)

REM Check if removable
findstr /C:"Removable" %TEMP%\disk_details.txt >nul
if %errorLevel% neq 0 (
    echo.
    echo ============================================================================
    echo WARNING: Disk %DISK_NUMBER% does NOT appear to be removable!
    echo ============================================================================
    echo.
    type %TEMP%\disk_details.txt
    echo.
    set /p OVERRIDE="Type OVERRIDE to continue anyway: "
    if /i not "%OVERRIDE%"=="OVERRIDE" (
        echo Operation cancelled.
        del %TEMP%\diskpart_check.txt >nul 2>&1
        del %TEMP%\disk_details.txt >nul 2>&1
        pause
        exit /b 0
    )
)

del %TEMP%\diskpart_check.txt >nul 2>&1
del %TEMP%\disk_details.txt >nul 2>&1

echo.
echo ============================================================================
echo YOU SELECTED: Disk %DISK_NUMBER%
echo ============================================================================
echo.
echo This will:
echo   1. Remove all partitions (FAST wipe)
echo   2. Create fresh MBR partition table
echo   3. Create single FAT32 partition
echo   4. Quick format (30 seconds)
echo   5. Ready for Raspberry Pi Imager!
echo.

set /p CONFIRM="Type YES to proceed: "
if /i not "%CONFIRM%"=="YES" (
    echo Operation cancelled.
    pause
    exit /b 0
)

echo.
echo ============================================================================
echo QUICK CLEANING SD CARD (Disk %DISK_NUMBER%)...
echo ============================================================================
echo.
echo [1/4] Removing partition table...

REM Quick clean optimized for modern SD cards
(
    echo select disk %DISK_NUMBER%
    echo clean
    echo convert mbr
    echo create partition primary
    echo select partition 1
    echo active
    echo format fs=fat32 quick label="RPIOS"
    echo assign
    echo exit
) > %TEMP%\diskpart_clean_quick.txt

echo [2/4] Creating new MBR...
echo [3/4] Creating FAT32 partition...
echo [4/4] Quick formatting...
echo.

diskpart /s %TEMP%\diskpart_clean_quick.txt

if %errorLevel% neq 0 (
    echo.
    echo ============================================================================
    echo ERROR: Cleaning failed!
    echo ============================================================================
    echo.
    echo Possible reasons:
    echo   - SD card is write-protected (check lock switch)
    echo   - Card is in use by another program
    echo   - Corrupted SD card hardware
    echo.
    del %TEMP%\diskpart_clean_quick.txt >nul 2>&1
    pause
    exit /b 1
)

echo.
echo ============================================================================
echo SUCCESS! SD Card is ready for Raspberry Pi OS!
echo ============================================================================
echo.

REM Verify
echo Verification:
echo list disk > %TEMP%\diskpart_verify.txt
diskpart /s %TEMP%\diskpart_verify.txt

echo.
echo ============================================================================
echo NEXT STEPS - DESKTOP OS (Recommended for first-time setup)
echo ============================================================================
echo.
echo 1. Download Raspberry Pi Imager:
echo    https://www.raspberrypi.com/software/
echo.
echo 2. Select OS: Raspberry Pi OS (64-bit) with Desktop
echo    - Has graphical interface for easy setup
echo    - Can test everything visually
echo    - Convert to Lite later for production
echo.
echo 3. Configure (click gear icon):
echo    [x] Set hostname: golfcart
echo    [x] Enable SSH
echo    [x] Set username: pi
echo    [x] Set password: (your choice)
echo    [x] Configure WiFi
echo    [x] Set timezone
echo.
echo 4. Write to this SD card
echo.
echo 5. Boot Raspberry Pi and test with GUI
echo.
echo 6. When ready for headless/production:
echo    - Re-run this script
echo    - Flash Raspberry Pi OS Lite (64-bit)
echo    - Install Golf Cart Audio Controller
echo.
echo ============================================================================
echo.
echo ============================================================================
echo SANDISK ULTRA - TIPS FOR BEST PERFORMANCE
echo ============================================================================
echo.
echo Your SanDisk Ultra is a great choice! Tips:
echo.
echo Performance Class:
echo   - Ultra cards are Class 10, U1, or U3
echo   - Perfect for Raspberry Pi
echo   - 80-100 MB/s read speeds
echo.
echo Maintenance:
echo   - Avoid removing during write operations
echo   - Keep firmware updated (auto-handled by Pi)
echo   - Backup your working image periodically
echo.
echo Lifespan:
echo   - Modern SD cards: 10,000+ write cycles
echo   - For audio playback: Will last years
echo   - Read operations don't wear the card
echo.
echo ============================================================================
echo.

REM Cleanup
del %TEMP%\diskpart_clean_quick.txt >nul 2>&1
del %TEMP%\diskpart_list.txt >nul 2>&1
del %TEMP%\diskpart_verify.txt >nul 2>&1

pause
