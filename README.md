# Wasn't Me (Message Sent)

[![make.fun](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![rank](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/didinska21/catkeys-1817/rank.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![reward](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/didinska21/catkeys-1817/reward.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)

Entry for the make.fun bounty "Deny Everything: The Cat on the
Keyboard": one picture of a cat caught on the keyboard, innocent
face, paw still on the keys, gibberish glowing on the screen.

`main.py` (Python standard library only) draws the frame shape by
shape at twice final size, downsamples it, and writes a 1024x1024
PNG to `/output/entry.png`. One paw denies everything; the other is
still pressing ENTER, and the screen already says MESSAGE SENT.

Run it with `python3 main.py`; it creates `/output/` if needed and
renders deterministically, with no network access and no image
libraries — the PNG encoder is hand-rolled on `zlib`.
