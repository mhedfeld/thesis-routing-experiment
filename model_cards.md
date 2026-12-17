# Model descriptions given to the agent (approach C)

Prices are caite credits. Image prices are for one 2K image before reference surcharges; video prices are per second at the engine's default resolution. Descriptions are taken from caite's model catalog (taglines and descriptions) and its routing notes, not from this experiment.

## Image models
| id | name | credits | est. seconds | description |
|---|---|---|---|---|
| nano-banana | Nano Banana | 19 | 10 | Google Gemini 2.5 Flash Image. Fast multi-image generator with good instruction following; fixed resolution, the older "classic" tier. |
| nano-banana-2 | Nano Banana 2 | 32 | 12 | Google Gemini 3.1 Flash Image. "Pro quality at Flash speed"; fast, wide aspect support, takes reference images. caite's general default. |
| nano-banana-2-1 | Nano Banana 2.1 | 24 | 12 | Successor of Nano Banana 2: "sharper images and text at Flash speed"; takes reference images. |
| nano-banana-pro | Nano Banana Pro | 64 | 25 | Gemini image pro tier: higher fidelity than Flash, up to 4K; strong at rendering text and at keeping a consistent look across references. |
| gpt-image-2 | GPT Image 2 | 31 (+5 per extra reference) | 40 | OpenAI. "Identity-preserving generator": strong prompt adherence and typography. Slower. |
| gpt-image-25-sunburst | GPT Image 2.5 Sunburst | 9 (+5 per reference image) | 35 | OpenAI precision tier: extra fidelity on fine detail and text; edits with an ad and product photos as references. Stricter content policy. Slower. |
| seedream-v5-pro | Seedream 5.0 Pro | 63 (+3 per extra reference) | 18 | ByteDance flagship visual fidelity: premium photorealistic, high-fidelity generation up to 2K. |

## Video engines (5-second clips in this experiment)
| id | name | credits per second | est. seconds | description |
|---|---|---|---|---|
| seedance | Seedance 2.0 Fast | 114 | 45 | ByteDance. "Prompt + refs, fast iteration": caite's clip default; takes product references and up to two avatars. |
| seedance-mini | Seedance 2.0 Mini | 73 | 45 | Budget 720p tier of Seedance 2.0; lighter and cheaper, still renders native audio. |
| seedance-25 | Seedance 2.5 | 222 | 70 | ByteDance flagship: longest takes, best motion, native audio; takes references and avatars. |
| gemini-omni-flash-12 | Gemini Omni Flash 1.2 | 33 | 60 | Google Gemini: native audio, 1080p, up to 15 s; avatars and products go in as reference images. |
| minimax-h3 | MiniMax H3 | 61 | 55 | MiniMax frontier: 2K, text/image/reference to video, synchronized native audio. |
| happy-horse | Happy Horse 1.0 | 66 | 60 | Alibaba: high-motion stylised video, text or image to video with synced dialogue; lower-cost native audio. |
