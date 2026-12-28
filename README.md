# Lokmat APPLLP 6 MAX Bootloader Unlock

Permanent bootloader unlock for the Lokmat APPLLP 6 MAX (Unisoc SL8541E, Android 8.1), using the CVE-2022-38694 BootROM exploit. No data wipe was needed.

> **Warning:** this rewrites boot partitions and could leave your watch unable to start. It has been tested on one watch. Use it at your own risk.

## Supported firmware

`LOKMAT_APPLLP_6_MAX_K18_V10A_HM_H20_EN_LMT_IP1.0_4.4V_20250915`

Check yours with `adb shell getprop ro.build.display.id`. The scripts stop if your files don't match this version.

## How it works

1. The exploit gets past BootROM's signature check and starts a patched flashing tool (`fdl1` and `fdl2`).
2. The tool writes three patched partitions:
   - `splloader`: no longer verifies the next boot stages
   - `trustos`: verified boot checks always pass
   - `uboot`: always reports the bootloader as unlocked
3. The backup copies (`uboot_bak`, `trustos_bak`, `splloader_bak`) are left stock.

Every patch is listed in [`patch.py`](patch.py).

## Requirements

- macOS or Linux (tested on an Intel Mac)
- A USB 2.0 port or adapter
- Python 3, git, a C compiler, `adb` and libusb (`brew install libusb` or `sudo apt install libusb-1.0-0-dev`)

The flashing files, `fdl1` and `fdl2`, come from the watch's firmware and are included in `stock/`.

## Entering BootROM mode

The white button is power and the orange button is action.

1. Shut the watch down.
2. Hold the orange button and connect the watch to its charging dock.

The screen stays black. The script continues on its own once it finds the watch.

## Unlock

1. Build the flashing tool:

   ```sh
   ./build.sh
   ```

2. Back up your boot partitions. Start the script, then put the watch in [BootROM mode](#entering-bootrom-mode):

   ```sh
   ./unlock.sh backup
   ```

   Keep a copy of the `stock/` folder somewhere safe.

3. Flash the unlock. Start the script, then enter BootROM mode again:

   ```sh
   ./unlock.sh flash
   ```

   Leave the watch on the dock until it restarts.

4. Once Android is up, check the result:

   ```sh
   adb shell getprop ro.boot.flash.locked
   ```

   `0` means unlocked.

## Good to know

- `LIBUSB_ERROR_TIMEOUT`, `CHECK_BAUD FAIL` and `FDL2: incompatible partition` can appear during a successful run.
- If the watch freezes, hold the power button (white) for 10 to 15 seconds.
- System updates may replace the patched partitions and lock the watch again.
- `./unlock.sh restore` writes the stock files back. It hasn't been tested on a watch yet.

## Credits

- [TomKing062](https://github.com/TomKing062/CVE-2022-38694_unlock_bootloader) for the exploit and `spd_dump`
- [Dunoguang](https://github.com/Dunoguang/SL8541E-BootChain) for the SL8541E research and the original `splloader`, `trustos` and `uboot` patches
