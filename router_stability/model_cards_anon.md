# Model descriptions given to the agent (anonymous variant: no model or vendor names)

Prices are caite credits. Image prices are for one 2K image before reference surcharges; video prices are per second at the engine's default resolution.

## Image models
| id | credits | est. seconds | description |
|---|---|---|---|
| M02 | 9 (+5 per reference image) | 35 | Precision tier: extra fidelity on fine detail and text; edits with an ad and product photos as references. Stricter content policy. Slower. |
| M03 | 32 | 12 | "Pro quality at Flash speed"; fast, wide aspect support, takes reference images. caite's general default. |
| M05 | 64 | 25 | Pro tier: higher fidelity than the Flash models, up to 4K; strong at rendering text and at keeping a consistent look across references. |
| M07 | 19 | 10 | Fast multi-image generator with good instruction following; fixed resolution, the older "classic" tier. |
| M09 | 31 (+5 per extra reference) | 40 | "Identity-preserving generator": strong prompt adherence and typography. Slower. |
| M11 | 24 | 12 | Successor of M03: "sharper images and text at Flash speed"; takes reference images. |
| M12 | 63 (+3 per extra reference) | 18 | Flagship visual fidelity: premium photorealistic, high-fidelity generation up to 2K. |

## Video engines (5-second clips in this experiment)
| id | credits per second | est. seconds | description |
|---|---|---|---|
| M01 | 73 | 45 | Budget 720p tier of M06; lighter and cheaper, still renders native audio. |
| M04 | 33 | 60 | Native audio, 1080p, up to 15 s; avatars and products go in as reference images. |
| M06 | 114 | 45 | "Prompt + refs, fast iteration": caite's clip default; takes product references and up to two avatars. |
| M08 | 66 | 60 | High-motion stylised video, text or image to video with synced dialogue; lower-cost native audio. |
| M10 | 222 | 70 | Flagship: longest takes, best motion, native audio; takes references and avatars. |
| M13 | 61 | 55 | Frontier model: 2K, text/image/reference to video, synchronized native audio. |
