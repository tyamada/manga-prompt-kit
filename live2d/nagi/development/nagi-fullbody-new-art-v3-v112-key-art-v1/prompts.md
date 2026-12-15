# v112 原画照合用イラストの画像生成指示

ChatGPTの組み込み画像生成を使用しました。参照1は[待機原画v3](../nagi-fullbody-new-art-v3/art/idle.png)、参照2は[対応表](artwork.json)に記載した各原画です。背景付きPNGで生成しました。

## 共通部分

Use case: illustration-story. Create one newly drawn clean 2D anime production key illustration for Seo Nagi, head to toe with uniform margins. Ref 1 is the binding identity, winter uniform and proportion reference: same asymmetric navy-purple hair and pupil color, pale lavender-white blouse, teal bow, dark pleated skirt with exactly the same hem-to-knee distance, dark knee socks, brown loafers. Ref 2 is the motion pose or face reference. Orthographic nearly frontal fixed camera, shoes fully in frame, no floor shadows, flat near-white backdrop, no text, no borders, no accessories, no other objects. Preserve the reference's detail and crisp colored ink.

## 共通部分に続けた個別指示

### wave-f008

Greeting early raise (0.27 s): use ref 2 for the barely lifting model-right arm on screen left. Relaxed hand angles down, elbow only slightly bends. Upper sleeve is a continuous pale fabric plane. Keep rear hair behind the sleeve, with a clean separation.

### wave-f036

Greeting rising (1.20 s): exactly follow the silhouette of ref 2. Right arm reaches diagonally down and out with the hand extended toward screen left, seen at an angle. Keep the shoulder-elbow-wrist axis; show sleeve folds as discrete soft tapered lines. Rear hair passes behind the elbow with separate tapered ends.

### explain-f025

Explaining gesture at 0.83 s. Follow ref 2 for the camera-relative right hand on screen left, elbow bent beside waist, palm partly up and thumb separated. Show all five naturally spaced fingers with slight foreshortening, not a wave. Match spaces between hair strands under elbow, sleeve overlapping the roots.

### bow-f037

Deepest point of a polite Japanese bow, 1.23 s: ref 2 determines modest downward pitch of head and hinged upper body, closed eyes, shoulders, and hair following gravity. Ear shows only the small portion exposed by hair; keep collar visible and crisp. Preserve reference standing leg stance and shoes planted.

### bow-f050

Beginning to rise from bow, 1.67 s: match ref 2's torso pitch, eyes still gently closed and arms resting beside front of skirt; both shoes planted. Keep the overlapping hair and shoulders clean and preserve the light cast shadow on center blouse without duplicate outlines.

### shift-f017

Lateral weight transfer, 0.57 s: exactly match ref 2 for left/right hip displacement and knee relationships, legs still on the original footprints with both soles on floor. Match width of the small gap between screen-left fingers, cuff and skirt; independently shaped fingers, no blended contour.

### shift-f037

Lateral weight transfer at 1.23 s: use ref 2 for pelvis/shoulder offset and stance, both shoes planted on the same original footprints. Draw the screen-left cuff, relaxed fingers, negative spaces at each skirt side and correct pleat silhouettes distinctly.

### turn-f017

Head turning toward screen left at 0.57 s, reproduce exact direction and amount of foreshortening from ref 2. Body in the frontal idle stance of ref 1. Match cheek/chin, visibility of both eyes, ear and asymmetrical fringe from ref 2; keep neck/collar clean at the pivot.

### turn-f064

Head turning toward screen right at 2.13 s. Use the deeper screen-right three-quarter direction of ref 2, with its cheek/jaw, offset nose/eyes, distinct far-eye visibility and asymmetric bangs, while the full body remains front-facing in idle with fixed shoulders, ribbon, skirt, feet.

### thinking-100

Front-facing full-body neutral idle stance. Apply exactly ref 2's quietly thinking face at 100%: asymmetric gently raised eyebrow, the exposed amount of eyebrow between bangs, slightly narrowed shaded lids and small closed neutral lips. Keep face subtle, eyes visible. Use original hand positions, shoulders and lower body from ref 1.

### surprise-50

Front-facing full-body neutral idle stance. Apply exactly ref 2's 50% quiet surprise: noticeably wider vertical eye openings and soft elevated eyebrows with the same iris size and color, small subtly parted lips, no exaggerated expression. Use original hand positions, shoulders and lower body from ref 1.

### mouth-100

Front-facing full-body neutral idle stance. Replicate ref 2's wide vertical speaking O mouth exactly, soft smile at mouth corners, distinct dark oral cavity and tongue color, calm eyes. Keep original idle body and slight natural hand curl. Mouth full opening is the only change from neutral stance.

### blink-both

Front-facing full-body identical idle posture. Both eyes gently closed, reproduce ref 2's clean subtly curved upper lash line and natural corners; no irises or sclera visible behind eyelids. Hair bangs remain layered and preserve the same outlines, mouth relaxed and closed.

### angle-minus12

Face-angle X = −12° direction, not a rotation of the body. Match ref 2's three-quarter head turned toward viewer left, especially the cheek/chin, nearby visible ear and far eye, nasal projection, and neck edge. Keep the collar, teal ribbon and shoulders front-facing and preserve the low body of ref 1.

### angle-plus12

Face-angle X = +12° direction, not a rotation of the body. Match ref 2's head turned toward viewer right, eye foreshortening, cheek and rounded chin, separate back hair and side lock, nearby ear under hair. Blend neck to front-facing collar naturally. Retain front-facing shoulders, teal ribbon and lower body of ref 1.

## wave-f053 の生成時に使った全文

Anime production key drawing, single full-body orthographic 2D standing figure of Seo Nagi. Reference 1 locks character identity, asymmetric navy-purple bangs, hair length, iris hue, pale lavender white winter blouse, teal ribbon, collar shape, skirt hem length, dark knee socks and brown loafers. Reference 2 locks pose and joint locations for the return after a greeting wave at 1.77 seconds: model right hand on viewer left palm facing out at chest height, fingers gently spread, bent elbow near body; left arm hangs. Copy the precise hand, elbow and shoulder silhouette from reference 2, with sleeve fabric gathering smoothly at the elbow and distinct dark rear hair behind the elbow with the natural open gaps between hair tips. Both soles at the same baseline. Head to toe with margins, matching standard character height. Crisp clean ink and anime cel shadows. Pure flat near-white background, no shadows on ground, no text, no other objects, single figure only. Repaint the full body as a fresh standalone key illustration.
