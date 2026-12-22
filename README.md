# Mifjpn Elytra Barrel Roll & Aero PBR — Bedrock Edition

![Bedrock](https://img.shields.io/badge/Bedrock_%26_Pocket-26.0%2B-0078D4?style=flat-square)
![Engine](https://img.shields.io/badge/min__engine__version-1.26.0-1f6feb?style=flat-square)
![Flight](https://img.shields.io/badge/F5_Chase_Flight-Mouse_Wheel_Toggle_Barrel_Roll-0284c7?style=flat-square)
![Pipeline](https://img.shields.io/badge/RenderDragon-256x128_Aero_Wing_PBR-8957e5?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-2ea043?style=flat-square)

Procedural **F5 Chase-View Elytra Barrel Roll & Coordinated Banking Kinetics (with Mouse-Wheel Hotbar Slot ON/OFF Toggle), 256x128 Aero-Titanium Elytra PBR, 3D Gyro-Ring Booster Rocket & FFT Slipstream Audio (`Mifjpn-Roll-Fly-Bedrock.mcpack`)** engineered from scratch for **Minecraft Bedrock & Pocket Edition 26.0+** (`min_engine_version: 1.26.0`, RenderDragon / Vibrant Visuals).

外部 Mod（Java / Fabric / Cicada 等）・外部画像・外部音源を一切使用せず、**`F5` キーの3人称後方チェイス視点（自分の背中と前方の空が同時に見渡せる視点）で滑空ボディと左右エリトラ翼が旋回角速度に応じてバンク＆連続360°バレルロールする Molang フライトアニメーション** と、**マウスホイール1ノッチで即座に水平安定モードへ切り替えられるスロットトグル機構** を `NumPy` + `Pillow` + 標準 `wave` から自動合成するパック（MITライセンス）です。

---

## Flight Controls / 操作方法（マウスホイール ON/OFF ＆ F5 チェイス視点）

1. **`F5` キー（3人称後方視点）**：自分の背中と進行方向の景色が見渡せるチェイスカメラにすると、旋回に合わせた機体バンク・左右エリトラのエルロンしなり・急旋回時の連続360°バレルロールがフルに楽しめます（1人称視点時は視界を妨げない控えめな手元バンクに自動抑制されます）。
2. **マウスホイール（ホットバースロット切替）で即座に ON / OFF**：
   * **バレルロール ON**：ホットバーを **「空スロット（素手）」** または **「ロケット花火（`firework_rocket`）」** に合わせているとき（3D ロケット花火のシアン発光ジャイロリングが回転して ON 状態を示します）。
   * **バレルロール OFF（水平安定着陸モード）**：マウスホイールを回して **それ以外のアイテム（剣・ツルハシ・松明・ブロック等）** に合わせるか、空中で **スニーク** を押している間は、滑らかに水平飛行姿勢へ安定します。

---

## Key Features / 技術仕様

* **Skin & Geyser-Safe Molang Flight Dynamics (`animations/mifjpn_roll_fly_chase.animation.json`)**
  * Overrides `animation.player.glide` and `animation.elytra.gliding` via the animation pool without touching `player.entity.json`, stacking cleanly with custom skins, Geyser servers, `Mifjpn-Grouby-Bedrock`, and `Mifjpn-Hyper-Globe-Bedrock`.
* **256×128 Aero-Carbon & Titanium-Spar Elytra PBR + 3D Gyro-Ring Booster Rocket (`attachables/firework_rocket.attachable.json`)**
  * Tapered falcon-wing membrane normal/MER maps (`M=238, R=34` leading spars + `E=168` cyan wingtip trim) and a 3D handheld firework booster with a spinning cyan gyro ring when Roll Mode is armed.
* **Click-Free Periodic-FFT Slipstream Wind & Afterburner Audio (`sounds/mifjpn_roll/*.wav`)**
  * Synthesizes a seamless 2.0-second `elytra.loop` slipstream waveform via inverse FFT and a punchy `firework.launch` booster swoosh.

---

## License

MIT License