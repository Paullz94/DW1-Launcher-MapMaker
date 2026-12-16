# Test 2

- Open Map Maker directly from the launcher's **Map Editor** button. Closing the editor makes the button available again.
- Choose original or custom maps from the redesigned start screen. Use **Game files** to change the disc or extracted folder.
- The event field tests now supply synthetic animation and object data and use a valid destination for original maps.

## Verification

The six packaged checks passed under Wine with native UCRT. The event tests covered 66 kinds of steps and ten templates. A synthetic mod could be installed and enabled. The selected profile survived a restart.

Native Windows testing with a supported disc remains open, including a playable custom map export, travel in both directions and saving after returning.

The SHA-256 for `DW1-Paired-Test-2.zip` is `da320ecc648de62c480cf4fd74730ccd90ce53bdbf429303e85e60701dcddd88`.

To verify it in PowerShell, run `Get-FileHash .\DW1-Paired-Test-2.zip -Algorithm SHA256`.
