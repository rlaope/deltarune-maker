# DELTARUNE cast and treasure chest

The four players use Dark World game art. Each character has separate PNGs for `down`, `left`, `right`, and `up` with frame indices 0 to 3. The PNGs retain their transparent native canvas. Runtime sprite size and timing belong to the reel.

- Kris, Susie, and hatless Ralsei use the original Chapter 2 movement frames. Susie and Ralsei's dialogue faces use the game's portrait resources. Kris's HUD portrait crops the head from the native front-facing overworld sprite. [Pinned Chapter 2 extraction](https://github.com/TeamBlossomDevs/DeltaruneDecomp_beta/tree/154f9a97b8f18fa6974e917c4c4e774bde6b7eba)
- Gerson's Chapter 4 side and front-facing PNGs use the original neutral and three-quarter genki art, reduced from exact 2× exports. His right-facing loop mirrors the left frames. His dialogue portrait crops the head from the same native art. The green alternate is the native ACT icon. [Gerson game art gallery](https://deltarune.wiki/w/Gerson#Gallery)
- Gerson's back-facing walk is the original `spr_gerson_outfit_walk_up`. Its four frames were decoded from the Chapter 4 `SPRT`, `TPAG`, and `TXTR` records and placed on their 33 × 39 native canvases. [Chapter 4 binary mirror](https://github.com/Mollomm1/test/tree/ac1db67df09e8ae48572c5de84b4b6ac5ebd1e67)
- The treasure chest uses the two original `spr_treasurebox` frames. Its opening sound is the native `snd_locker` called by the original interaction. [Chest art](https://github.com/TeamBlossomDevs/DeltaruneDecomp_beta/tree/154f9a97b8f18fa6974e917c4c4e774bde6b7eba/sprites/spr_treasurebox) · [Chest interaction](https://github.com/TeamBlossomDevs/DeltaruneDecomp_beta/blob/154f9a97b8f18fa6974e917c4c4e774bde6b7eba/objects/obj_treasure_room/Other_10.gml)
- Dialogue voicefonts use native `snd_txtsus`, `snd_txtral`, and `snd_txger`. Kris is silent.

[Asset manifest](manifest.json) records the original source, preparation, dimensions or audio properties, and SHA-256 of each local file.
