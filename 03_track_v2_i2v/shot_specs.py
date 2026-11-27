#!/usr/bin/env python3
"""
Shot-by-shot constitution & live-action re-imagining specs for Version 2:
  gemini-nano-banana-2.1 (65mm photoreal Start/End keyframes)
  -> gemini-omni-1.2-flash (two-frame live-action interpolation, 1080p)

Grounded strictly on 00_constitution/source_prompt_pack.md (§3-§8, §11, §12.4).
"""

import os as _os
BASE_DIR = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
CONSTITUTION_DIR = _os.path.join(BASE_DIR, "00_constitution")
REFS_DIR = _os.path.join(CONSTITUTION_DIR, "refs")
SLICES_DIR = _os.path.join(BASE_DIR, "00_source_slices")
AUDIO_MASTER = BASE_DIR + r"\01_audio\the_last_light_master_audio.m4a"
TRACK_DIR = BASE_DIR + r"\03_track_v2_i2v"

ACTIVE_W = 1920
ACTIVE_H = 804
CANVAS_W = 1920
CANVAS_H = 1080
BAR_TOP = (CANVAS_H - ACTIVE_H) // 2  # 138
FPS = 24
TOTAL_FRAMES = 2112  # 88.000s

# Global 65mm live-action style prefix for Nano Banana 2.1 keyframe re-imagining
LIVE_ACTION_STYLE_BLOCK = (
    "Live-action 65mm anamorphic theatrical film still photograph shot on ARRI Alexa 65 with vintage Panavision anamorphic lenses, "
    "inspired by Denis Villeneuve's Dune and Roger Deakins cinematography, ultra-detailed physical production design and real weathered materials: "
    "hand-hammered cream-enameled steel with burnished gold trim, heavy woven crimson wool cloth, tarnished riveted bronze, dark fractured basalt stone, "
    "crystalline pale hexagonal salt flats, natural atmospheric dust haze, rich golden-hour specular highlight dynamic range, subtle 65mm film grain, "
    "soft optical bloom, filmic contrast, NO CG plastic sheen, NO video-game rendering look, NO lens-flare streaks. "
    "World physics: dried sea bed of pale salt at equinox sunset; sun is ALWAYS due west casting long raking shadows east; "
    "only two light sources govern the scene: warm golden sunlight (#F2B35B) versus violet colour-eating firelight (#8A5CFF). "
    "Steady west wind blows all capes, banners, smoke plumes, and dust eastward. "
    "CRITICAL NEGATIVES: ZERO visible human faces or hair (all faces strictly concealed by cowls, full box-helm, saffron veil, hoods, or deep silhouette backlight); "
    "ZERO burning eye towers, single black spike towers, gothic cathedrals, floating castles, crown spires, ray-burst sun emblems, Siren Head or Souls-boss tropes; "
    "ZERO text, subtitles, logos, or watermarks."
)

# Short anti-hallucination guardrail appended to every Omni 1.2 Flash prompt
OMNI_GUARDRAIL = (
    "Shot on 65mm anamorphic live-action cinema film with realistic physical weight, weathered metal/cloth/stone textures, "
    "natural cloth physics, rich golden-hour dynamic range, subtle film grain, NO lens-flare streaks. "
    "Single continuous unbroken shot, no scene cuts, no camera jump cuts, no dialogue, no text overlays, no watermarks, "
    "no visible faces or hair, no burning eye tower, preserve exact left-to-right screen geography and 2.39:1 black letterbox matte bars."
)

# Exact 16 shots from §8 (frame counts sum to 2112 = 88.000s @ 24fps)
SHOTS = [
    {
        "id": "S01",
        "title": "Ignition",
        "act": "I",
        "start_frame": 1,
        "end_frame": 144,
        "frames": 144,
        "duration_s": 6,
        "refs": ["ref_velkra_lanternhold.png"],
        "color_note": "Sun west 7.2deg 3400K, warm haze #C9A27E, lavender-to-peach dusk sky, violet fortress seams #7A4BD1. NO pure white-gold.",
        "first_kf_prompt": (
            "Re-imagine the first input frame into a breathtaking 65mm live-action telephoto film still, matching its exact camera framing, horizon line, "
            "and silhouette proportions 1:1 while adopting the hyper-realistic weathered basalt and dusk atmosphere from the fortress reference image. "
            "Extreme telephoto 135mm establishing shot across a vast pale cracked salt plain at golden dusk. 4.5 km away on the horizon stands the colossal "
            "440m Velkra Lanternhold: a massive dark basalt circular drum fortress topped by an onion-shaped dome cage of 24 curving dark stone ribs, "
            "slender needle spires tucked inside the rib cage, and a hexagonal open iron lantern cage at the summit. "
            "START STATE (before ignition): the fortress is a brooding dark purple-black basalt silhouette in 4.5 km of warm peach-lavender atmospheric haze; "
            "neither the summit lantern nor the hexagonal base gate is fully blazing yet; tiny cream-and-bronze square army blocks line the distant lower plain. "
            "STRICT: onion-rib dome silhouette ONLY — NO eye shape, NO burning eye, NO gothic cathedral spires."
        ),
        "last_kf_prompt": (
            "Re-imagine the first input frame into a breathtaking 65mm live-action telephoto film still, matching its exact camera framing, horizon line, "
            "and slightly pushed-in proportions 1:1 while adopting the hyper-realistic weathered basalt and violet firelight from the fortress reference image. "
            "Extreme telephoto 135mm establishing view across the pale salt plain toward the colossal 440m 24-rib onion-cage basalt fortress Velkra Lanternhold. "
            "END STATE (full ignition): the hexagonal lantern cage at the 420m summit blazes with intense violet fire (#8A5CFF); bright violet glowing seams "
            "run all the way down the inner grooves of all 24 curving stone ribs; dense dark flocks of salt-crows are bursting upward off the ribs into the lavender-peach sky; "
            "at the fortress base, the 40m hexagonal archway gate is now freshly filled with roaring violet flame. Tiny cream-and-bronze army blocks remain along the lower plain."
        ),
        "i2v_prompt": (
            "Use the first image as the starting frame and the second image as the final frame. "
            "Single continuous unbroken 6-second extreme telephoto 135mm establishing shot slowly pushing forward and tilting slightly up across a vast pale salt plain at dusk. "
            "[0.0-1.6s] Calm warm dusk stillness over the distant 440m 24-rib onion-cage basalt fortress and tiny cream army blocks below. "
            "[1.6-5.5s] The hexagonal lantern cage at the summit suddenly ignites with violet fire; liquid violet light races downward along all 24 curving basalt ribs as dark flocks of salt-crows erupt off each rib tier into the peach-lavender sky. "
            "[5.5-6.0s] As the violet seams reach the massive stone drum base, the hexagonal west gate roars alive with violet flame. "
            "Locked horizon, real atmospheric haze, steady west wind blowing smoke/crows subtly eastward."
        ),
    },
    {
        "id": "S02",
        "title": "Empty Blade",
        "act": "I",
        "start_frame": 145,
        "end_frame": 288,
        "frames": 144,
        "duration_s": 6,
        "refs": ["ref_heroes_party.png"],
        "color_note": "Backlit west sun 6.7deg 3290K, long shadows toward camera, Dawnedge matte grey (#8D8F94) -> tiny 0.004 first gold spark at very tip ONLY. NO pure white-gold.",
        "first_kf_prompt": (
            "Re-imagine the first input frame into a museum-grade 65mm live-action wide film still, preserving exact framing, hero silhouette order, backlit sun position, "
            "and long shadows stretching toward the camera 1:1, while upgrading all four heroes from CG to tangible live-action cinema wardrobe matching the heroes reference sheet. "
            "Low 28mm backlit shot from 9m behind four armoured heroes on the pale salt plain facing the low golden setting sun in the west (exact left-to-right order matching input frame): "
            "left, tall robed Siel in pleated saffron wool and draped veil holding a 2.6m brass staff topped with a thin 2.2m glass ring lens edge-on; "
            "center-left, slender hooded swordswoman Ria in hammered cream-enamel armor with burnished gold trim, deep hooded cowl (NO visible face or hair), "
            "and heavy woven crimson wool half-cape (#A3322A) blowing east, reaching to draw her matte-grey crystal sword Dawnedge from her back scabbard; "
            "center-right, small moss-hooded archer Ine with recurve bow; "
            "far-right, towering 1.98m Gorvan in dark teal quilted surcoat and hammered bronze box-helm holding his colossal riveted convex bronze tower mirror shield. "
            "Ahead on the sunlit plain, thousands of cream-and-bronze army infantry wait in square blocks with banners leaning east. "
            "Fixes CG toy armor look completely: real dust, weathered hammered metal, woven wool, leather straps, rich golden-hour rim light."
        ),
        "last_kf_prompt": (
            "Re-imagine the first input frame into a breathtaking 65mm live-action 45m elevated aerial crane film still, matching its exact steep high-angle perspective, "
            "rectangular infantry block layout, pale salt ground texture, and golden sun reflection geometry 1:1! "
            "The camera has craned 45 meters high into the warm dusk air looking sharply down over the Sunward Compact army arrayed on the pale cracked salt plain: "
            "in the center, a dense crisp square formation of hundreds of cream-and-bronze armored soldiers raising convex hammered bronze mirror shields overhead, "
            "catching blazing golden-hour specular glints from the low western sun; in the upper-right and upper-left, disciplined square blocks of pikemen with bristling 4.5m pikes "
            "casting crisp parallel raking shadows eastward across the dusty pale salt crust. Photoreal thousands of real costumed extras, weathered bronze glints, atmospheric dust haze."
        ),
        "i2v_prompt": (
            "Use the first image as the starting frame and the second image as the final frame. "
            "Single continuous unbroken 6-second 28mm backlit wide shot that transitions smoothly into a majestic 45-meter crane-up. "
            "[0.0-1.2s] With organic physical weight and zero clipping, the hooded cream-armoured swordswoman smoothly draws the long matte-grey crystal sword clear of her back scabbard, sweeps it gracefully out to her right, and lifts the blade 40 degrees toward the low western sun; her crimson wool half-cape billows naturally eastward. "
            "[1.2-2.7s] Across the vast square army blocks ahead, row after row of soldiers from the back forward hoist convex bronze mirror shields overhead in a shimmering metallic wave; at 2.1s a tiny solitary spark of warm gold ignites on the sword's very tip. "
            "[2.7-6.0s] The camera cranes smoothly 45 meters upward and tilts down over hundreds of gleaming bronze shields flashing in the low golden sun and cloth banners straining east in the wind."
        ),
    },
    {
        "id": "S03",
        "title": "The Pour",
        "act": "II",
        "start_frame": 289,
        "end_frame": 384,
        "frames": 96,
        "duration_s": 4,
        "refs": ["ref_golem_faded_army.png", "ref_velkra_lanternhold.png"],
        "color_note": "Dusty amber haze #A88B6E, charcoal-skinned Faded #1E1C22 with violet cracks #7A4BD1, angular dark basalt golems, violet hex gate behind.",
        "first_kf_prompt": (
            "Re-imagine the first input frame into a gritty 65mm live-action 135mm telephoto war-epic film still, matching exact canyon rim curve, depth layers, "
            "and composition 1:1 while using the photoreal creature/basalt textures from the golem/Faded and fortress reference sheets. "
            "Telephoto shot of a jagged dark basalt canyon rim curving diagonally across the frame in dusty amber dusk haze. "
            "START STATE: a dark tide of hundreds of stooped, gaunt 2.1m charcoal-skinned Faded humanoids with glowing violet veins/cracks across their skin begins spilling over the rocky lip onto the pale salt plain; "
            "the angular dark basalt boulder heads of five colossal 18m stone golems are just beginning to crest above the canyon rim; "
            "looming in the haze behind them stands the curved dark basalt drum wall of Velkra Lanternhold with its glowing violet hexagonal gate."
        ),
        "last_kf_prompt": (
            "Re-imagine the first input frame into a gritty 65mm live-action 135mm telephoto war-epic film still, matching exact canyon rim curve and framing 1:1 "
            "while using the photoreal creature/basalt textures from the golem/Faded and fortress reference sheets. "
            "END STATE: the flood of thousands of stooped charcoal-skinned Faded with glowing violet cracks now pours thickly over the canyon rim spreading across the pale salt flats in swirling amber dust; "
            "all five colossal 18m golems made of massive jagged angular basalt boulders bound together by glowing violet iron chain cores have heaved their huge rocky heads and massive shoulders high above the canyon edge, "
            "dust cascading off their salted stone plates; the curved basalt fortress drum and blazing violet hexagonal gate loom behind."
        ),
        "i2v_prompt": (
            "Use the first image as the starting frame and the second image as the final frame. "
            "Single continuous unbroken 4-second 135mm telephoto shot with subtle realistic handheld tension drift across a curving basalt canyon rim at dusk. "
            "[0.0-4.0s] A relentless flood of stooped charcoal-skinned Faded figures veined with violet cracks scrambles and pours over the rocky canyon lip onto the pale salt plain, kicking up amber dust blowing east. "
            "Slowly and with immense geological weight (3x slower than humans), five colossal 18-meter golems assembled from jagged basalt boulders bound by glowing violet chain hearts heave themselves upward from head-height to towering shoulders over the rim, shedding dust and salt rubble. "
            "Behind them the colossal basalt fortress drum and violet hexagonal gate pulse steadily."
        ),
    },
    {
        "id": "S04",
        "title": "Concentration",
        "act": "II",
        "start_frame": 385,
        "end_frame": 504,
        "frames": 120,
        "duration_s": 5,
        "refs": ["ref_golem_faded_army.png"],
        "color_note": "Sun west 3000K, dusty amber #A88B6E, solar beam core #FFE2A8 (warm golden-amber, NOT pure white-gold #FFF3D6), black scorched corridor + white salt powder bursts.",
        "first_kf_prompt": (
            "Re-imagine the first input frame into an awe-inspiring 65mm live-action 35mm wide film still, matching exact cliff-top plateau geometry, 12 mirror dish array positions, "
            "and plain below 1:1 while applying photoreal weathered bronze/stone textures from the battle reference sheet. "
            "Elevated 35mm camera positioned behind and above a battery of twelve colossal 10-meter concave parabolic mirror dishes built of 96 gleaming hammered bronze facets "
            "with verdigris copper rims mounted on heavy hexagonal stone turntables atop a stratified cliff-top salt plateau at dusk. "
            "START STATE (before firing): the 12 giant bronze mirror dishes catch warm golden sunset light from the left, angled in readiness overlooking the vast hazy pale salt plain below "
            "where a dense dark horde of charcoal Faded swarms across the flat ground; no solar beams are firing yet."
        ),
        "last_kf_prompt": (
            "Re-imagine the first input frame into an awe-inspiring 65mm live-action 35mm wide film still, matching exact cliff-top plateau and 12 mirror dish positions 1:1. "
            "END STATE (beams fading after sweep): the twelve 10m polished bronze faceted mirror dishes have rotated in unison pointing left-ward across the plain below; "
            "the twelve intense warm golden-amber sunbeams (#FFE2A8) are just fading out after sweeping right-to-left across the enemy horde, leaving behind a razor-straight "
            "24-meter-wide blackened scorched corridor burned cleanly through the dark Faded army on the salt plain below, with plumes of chalky white salt-ash powder and dark smoke leaning eastward in the west wind."
        ),
        "i2v_prompt": (
            "Use the first image as the starting frame and the second image as the final frame. "
            "Single continuous unbroken 5-second locked 35mm elevated shot from behind twelve colossal 10-meter polished bronze concave mirror dishes on a cliff plateau at dusk. "
            "[0.0-1.0s] Massive gears groan as the twelve bronze parabolic dishes align; at 1.0s all twelve dishes snap into lock with a subtle camera shudder and fire twelve blazing golden-amber solar beams converging onto one searing focal point on the salt plain below. "
            "[1.0-4.5s] The converged blinding focal spot sweeps smoothly and rapidly from right to left across the dark Faded horde; wherever it strikes, figures erupt into clouds of chalky white salt powder and leave a straight blackened 24m scorched corridor with dark smoke leaning eastward. "
            "[4.5-5.0s] The twelve converging beams dim and fade out over the final half-second, leaving the smoking black corridor carved across the battlefield."
        ),
    },
    {
        "id": "S05",
        "title": "The Clash",
        "act": "II",
        "start_frame": 505,
        "end_frame": 720,
        "frames": 216,
        "duration_s": 9,
        "refs": ["ref_golem_faded_army.png"],
        "color_note": "High aerial orbit, sun west 4.99deg 2905K, dusty warm amber haze #A88B6E, left=cream/bronze Compact, right=dark violet-cracked Faded split by straight black scorched corridor.",
        "first_kf_prompt": (
            "Re-imagine the first input frame into an epic 65mm live-action aerial war-cinema still (like Dune / Gladiator large-scale practical miniatures and thousands of real soldiers), "
            "matching exact aerial perspective, army line positions, black scorched corridor, and golem placement 1:1. "
            "High 120m aerial 35mm crane view looking down across the vast pale hexagonal salt plain battlefield at golden sunset: "
            "on the LEFT, disciplined square blocks of Sunward Compact infantry in cream tunics, gleaming bronze mirror shields, and bristling 4.5m pikes advance eastward; "
            "on the RIGHT, a sprawling dark sea of charcoal-skinned Faded with tiny glinting violet cracks surges westward, cleanly bisected by the straight blackened 24m scorched corridor from S04; "
            "two colossal 18m angular basalt stone golems stride heavily through the dark horde casting immense long shadows eastward. "
            "START STATE (moments before impact): a narrow gap of pale salt still separates the two converging front lines in the center."
        ),
        "last_kf_prompt": (
            "Re-imagine the first input frame into an epic 65mm live-action aerial war-cinema still, matching exact orbited aerial angle, battlefield layout, "
            "scorched black corridor, dust plumes, and northern cavalry wedge 1:1. "
            "END STATE (after 36-degree slow aerial orbit): the two vast armies are locked in violent collision along the central front, with a billowing ridge of sunlit translucent amber dust rising "
            "only along the impact seam and drifting east; the straight black scorched corridor remains clearly visible splitting the dark horde on the right; "
            "on the upper northern flank, a fast wedge of 200 armored cavalry trailing a long plume of sunlit dust has slammed into the side of the Faded horde; "
            "the two massive 18m basalt stone golems stride menacingly through the melee casting colossal raking shadows east across the warm amber haze."
        ),
        "i2v_prompt": (
            "Use the first image as the starting frame and the second image as the final frame. "
            "Single continuous unbroken 9-second high aerial 35mm crane shot orbiting slowly and steadily across the vast dusk salt-plain battlefield. "
            "[0.0-1.0s] Disciplined cream-and-bronze infantry blocks on the left and the sprawling dark violet-cracked Faded horde on the right (split by the straight black scorched corridor) charge together across the shrinking pale salt gap. "
            "[1.0-5.0s] At 1.0s the two army fronts collide violently at center; sunlit translucent dust billows upward right along the line of contact and spreads outward along both flanks as two colossal 18-meter basalt golems lumber ponderously through the horde casting long shadows east. "
            "[5.0-9.0s] At 5.0s a fast wedge of cavalry trailing a bright tail of golden dust drives hard into the northern flank as the camera completes its majestic continuous orbit in warm amber haze."
        ),
    },
    {
        "id": "S06",
        "title": "Smoke and Flare",
        "act": "III",
        "start_frame": 721,
        "end_frame": 840,
        "frames": 120,
        "duration_s": 5,
        "refs": ["ref_heroes_party.png"],
        "color_note": "FRONTAL VIEW — ALL FOUR HEROES RUNNING STRAIGHT TOWARD THE CAMERA (we see their FRONTS/CHESTS, NEVER their backs!). ZERO visible human faces/eyes/hair (pitch-black shadow inside hoods, solid bronze box-helm, solid opaque veil). Sun west behind them 3.99deg 2700K swallowed by towering brown smoke #5A4A40; Dawnedge 44% dim warm gold (#F2B35B) from tip; flare arrow cold bluish-white 4-point star (#F4F1FF) bursting INSIDE right lobe of smoke.",
        "first_kf_prompt": (
            "Re-imagine the first input frame into a visceral, museum-grade 65mm live-action 40mm front-tracking film still, preserving exact frontal running-toward-camera orientation, "
            "exact left-to-right hero positions, scorched black corridor with low pale ash mounds, backlit golden sun behind them, and chaotic clashing armies along both flanks 1:1 "
            "using the live-action costumes from the heroes reference sheet. "
            "CRITICAL CAMERA & ORIENTATION LOCK: The camera tracks BACKWARD directly IN FRONT OF the four armored heroes as ALL FOUR SPRINT FULL-SPEED STRAIGHT TOWARD THE CAMERA — "
            "we clearly see their FRONT CHESTPLATES, FRONT BELTS, FRONT KNEES DRIVING FORWARD, and FRONT SILHOUETTES heavily rim-lit from behind (STRICTLY FRONT-FACING TOWARD CAMERA, NEVER seen from behind, NEVER running away!). "
            "EXACT FOUR HEROES LEFT-TO-RIGHT (ZERO visible faces, eyes, mouths, or hair on ANY hero!): "
            "1) FAR-LEFT: towering 1.98m Gorvan sprinting toward camera in dark teal quilted surcoat and hammered bronze pauldrons, solid bronze SQUARE BOX-HELM facing forward with pitch-black narrow slit, carrying his massive convex hammered-bronze hexagonal tower shield on his side facing outward right; "
            "2) CENTER-LEFT: slender Ria sprinting straight toward camera in weathered cream-enamel front breastplate with gold trim, deep cowl hood shrouding her entire face in a 100% PITCH-BLACK VOID (ZERO facial features, ZERO hair!), crimson wool half-cape streaming back off her enlarged left pauldron, right hand holding Dawnedge angled low with warm dim amber-gold glow along 44% toward the tip (hilt dark matte grey, NOT pure white-gold!); "
            "3) CENTER-RIGHT: tall Siel sprinting forward in front-pleated saffron linen robe with high collar and completely OPAQUE pale cream-linen face veil (ZERO eyes/nose/mouth!), holding the tall 2.2m circular glass ring lens vertically EDGE-ON catching golden rim light; "
            "4) FAR-RIGHT: small nimble Ine sprinting forward in weathered moss-green hood and leather cuirass, face 100% hidden in deep pitch-black shadow inside hood, gripping her recurve bow. "
            "BACKGROUND START STATE: Wide straight blackened scorched corridor dotted with pale salt-ash mounds; low golden setting sun directly behind them over distant backlit pikemen spears; dark violet-cracked Faded horde clashing along left and right edges; NO golem in center; long dark shadows stretching forward toward the camera."
        ),
        "last_kf_prompt": (
            "CRITICAL LOCKED-TRACKING TEMPORAL EDIT: Keep the EXACT same 40mm backward-tracking frontal camera angle, exact scorched black corridor, and exact four front-facing heroes "
            "SPRINTING STRAIGHT TOWARD THE CAMERA (matching Image 1's exact live-action costumes, front-facing chests/knees, left-to-right order Gorvan -> Ria -> Siel -> Ine, and 100% ZERO VISIBLE FACES/HAIR!). "
            "Apply ONLY the exact end-of-shot lighting & smoke-flare transformation shown in Opus's S06_last (Image 2): "
            "1) A colossal, towering billowing column of thick dark brown-umber battlefield smoke (#5A4A40) has surged straight up behind the four sprinting heroes, completely swallowing the setting sun (only a dim muffled dull-red ember of sun barely glows inside the dark smoke), plunging the scorched corridor and the heroes' fronts into moody dramatic backlit shadow; "
            "2) High inside the upper-right lobe of the massive brown smoke column (above Siel/Ine), Ine's flare arrow has burst into a razor-sharp, brilliant COLD BLUISH-WHITE 4-POINTED STAR FLARE (#F4F1FF) illuminating the dense swirling brown smoke clouds dramatically from within and casting crisp cool-white rim highlights over the four masked/hooded front-facing sprinting silhouettes! "
            "3) Ria's crystal blade Dawnedge remains stalled at 44% dim warm amber-gold glow (NEVER pure white-gold!). STRICT: ALL FOUR HEROES FACE FORWARD TOWARD CAMERA WITH ZERO VISIBLE FACES, EYES, OR HAIR!"
        ),
        "i2v_prompt": (
            "Use the first image as the starting frame and the second image as the final frame. "
            "Single continuous unbroken 5-second low 40mm tracking shot pulling smoothly BACKWARD at full sprint speed directly IN FRONT OF all four armored heroes charging straight TOWARD THE CAMERA along the blackened scorched corridor. "
            "CRITICAL: ALL FOUR HEROES RUN FORWARD STRAIGHT TOWARD THE CAMERA FOR THE ENTIRE 5 SECONDS (we see their front armor, chests, driving knees, and billowing cloaks streaming behind them — NEVER turning away, ZERO visible human faces or hair under their hoods/box-helm/veil!). "
            "[0.0-1.25s] Heavy boots pound ash and salt dust toward the lens as Gorvan (left, bronze box-helm & tower shield), Ria (center-left, cream front armor, crimson half-cape whipping back, sword glowing warm gold along 44%), Siel (center-right, saffron robe, opaque veil, vertical glass ring lens edge-on), and Ine (far-right, moss hood & bow) sprint relentlessly toward the camera while armies clash on both flanks. "
            "[1.25-2.35s] At 1.25s a colossal towering column of thick dark brown smoke erupts upward behind them swallowing the low setting sun; warm golden light drops into deep smoky dusk gloom and Dawnedge's golden glow stalls. "
            "[2.35-2.60s] While still sprinting forward at 2.38s, small hooded Ine tilts her recurve bow upward and looses a flare arrow high into the right side of the dark smoke column; at 2.50s a dazzling cold bluish-white 4-pointed star flare (#F4F1FF) bursts inside the smoke column, lighting the swirling brown smoke clouds dramatically from within. "
            "[2.60-5.0s] Lit from behind by the blazing cold-white smoke flare, all four masked/hooded heroes keep charging relentlessly straight toward the camera through drifting ash and battlefield smoke."
        ),
    },
    {
        "id": "S07",
        "title": "First Proof",
        "act": "III",
        "start_frame": 841,
        "end_frame": 960,
        "frames": 120,
        "duration_s": 5,
        "refs": ["ref_golem_faded_army.png", "ref_heroes_party.png", "ref_velkra_lanternhold.png"],
        "color_note": "Low wide 28mm dusk, warm gold reflected sunbeam #F2B35B/#FFD27A piercing violet chain heart #8A5CFF -> chains turn white-hot and snap! Onion fortress behind.",
        "first_kf_prompt": (
            "Re-imagine the first input frame into a monumental 65mm live-action 28mm low-angle creature-action film still, matching exact ground-level camera perspective, "
            "colossal golem on screen-LEFT, small heroes below, Gorvan on lower-RIGHT, and curved fortress drum backdrop 1:1 using the golem, hero, and fortress reference sheets. "
            "Ground-level 28mm wide-angle shot looking up past three tiny masked/hooded heroes standing below center-left (Ria, Siel, Ine — zero visible faces!) and tall box-helmed Gorvan on lower-right "
            "at a towering 18-meter basalt boulder golem dominating the LEFT side of frame (30 massive jagged volcanic boulders crusted with pale salt, bound around a glowing violet chain heart). "
            "START STATE: the colossal stone golem looms mid-strike raising its massive boulder fist over the salt plain; behind them rises the monumental curved dark basalt drum and soaring 24 stone ribs "
            "of Velkra Lanternhold with glowing violet seams and hexagonal gate in dusty dusk haze."
        ),
        "last_kf_prompt": (
            "Re-imagine the first input frame into a monumental 65mm live-action 28mm upward-tilted action film still, matching exact tilted-up framing, exploding basalt boulders "
            "bursting outward into two shattering halves, glowing white-hot snapping chains, and towering 24-rib onion fortress backdrop 1:1. "
            "END STATE (peak collapse): the camera has whipped upward to look straight at the 18-meter basalt golem shattering mid-air; "
            "the 24 glowing violet chain links inside its core have flared searing incandescent white-hot and violently snapped apart from Gorvan's reflected sunbeam, "
            "blasting all 30 colossal jagged dark basalt boulders outward amid flying salt dust, sparks, and broken chain shards against the massive curving ribs of Velkra Lanternhold behind."
        ),
        "i2v_prompt": (
            "Use the first image as the starting frame and the second image as the final frame. "
            "Single continuous unbroken 5-second ground-level 28mm wide action shot with intense physical weight and motion blur. "
            "[0.0-1.42s] The towering 18-meter basalt boulder golem brings its gigantic stone fist smashing violently into the salt crust in front of the tiny armored heroes, blasting up salt debris, then rears upward exposing its glowing violet chain heart 12 meters high. "
            "[1.42-2.92s] At 2.29s the tall box-helmed shield bearer plants his boots and tilts his polished convex bronze tower shield, ricocheting a blinding shaft of warm golden sunlight straight into the golem's violet chain heart; from 2.33s to 2.92s the camera whips dynamically upward to frame the giant's core. "
            "[2.92-5.0s] One by one the violet iron chain links flare incandescent white-hot under the concentrated sunbeam; the massive golem shudders violently; at 4.75s the chains snap and thirty massive jagged basalt boulders explode outward and begin crashing down in front of the colossal 24-rib onion fortress."
        ),
    },
    {
        "id": "S08",
        "title": "The Threshold",
        "act": "III",
        "start_frame": 961,
        "end_frame": 1056,
        "frames": 96,
        "duration_s": 4,
        "refs": ["ref_heroes_party.png", "ref_velkra_lanternhold.png"],
        "color_note": "Sun breaks back through 2420K, Dawnedge resumes charging to 0.57 warm gold (#F2B35B). Fixes §12.4 cape jitter -> smooth heavy wool cape flow east!",
        "first_kf_prompt": (
            "Re-imagine the first input frame into an ultra-wide 65mm live-action 18mm anamorphic film still, matching exact 3/4 side-tracking framing of the four heroes, "
            "scattered collapsed basalt golem rubble, drifting brown smoke, and plaza threshold 1:1 using the heroes and fortress reference sheets. "
            "18mm wide tracking angle alongside the four masked/hooded heroes (zero visible faces!) as they emerge from drifting brown battlefield smoke past freshly tumbled piles of jagged dark basalt boulders "
            "(collapsed golem rubble) onto the pale hexagonal salt-stone paving of the vast Threshold Plaza. "
            "START STATE: heavy woven crimson wool half-cape on Ria drapes smoothly and naturally eastward in the steady west wind (zero stiffness or jitter); "
            "warm golden low sunlight breaks back through the clearing smoke onto their hammered cream/bronze/saffron armor and robes, and Dawnedge in Ria's hand glows warm gold along 57% of its blade from the tip."
        ),
        "last_kf_prompt": (
            "Re-imagine the first input frame into an awe-inspiring 65mm live-action 18mm ultra-wide architectural reveal still, matching exact craned-up framing "
            "and full-height fortress proportion 1:1 using the fortress and heroes reference sheets. "
            "END STATE: the 18mm camera has craned upward to 14m height looking past the four tiny heroes standing on the pale hexagonal-paved plaza (with scattered basalt rubble behind them) "
            "to reveal the ENTIRE 440-meter height of Velkra Lanternhold in one monumental frame: the massive 180m-radius sloped basalt drum with its 40m violet-lit hexagonal west gate across the stone bridge, "
            "all 24 colossal curving stone ribs arching outward and inward into an onion-shaped cage laced with violet inner seams and hanging iron chains, slender dark needle spires inside the cage, "
            "and the blazing hexagonal violet lantern cage at the 420m summit against the deepening purple-peach dusk sky. STRICT: onion-rib cage ONLY, NO burning eye or gothic spires."
        ),
        "i2v_prompt": (
            "Use the first image as the starting frame and the second image as the final frame. "
            "Single continuous unbroken 4-second 18mm ultra-wide anamorphic camera move. "
            "[0.0-1.5s] The camera glides smoothly alongside the four armored heroes as they step out of drifting battlefield smoke past low mounds of shattered basalt golem rubble onto the bright pale hexagonal-paved plaza; Ria's heavy crimson wool half-cape flows smoothly and naturally eastward with realistic fabric weight (no jitter), warm golden sunset light breaks cleanly over their shoulders, and her sword glows steadily warmer gold along 57% of its blade. "
            "[1.5-4.0s] The camera cranes smoothly upward and tilts up to reveal the full staggering 440-meter silhouette of the 24-rib onion-cage basalt fortress, glowing violet hexagonal gate, slender inner needle towers, and blazing summit lantern cage towering overhead."
        ),
    },
    {
        "id": "S09",
        "title": "The Demon King",
        "act": "IV",
        "start_frame": 1057,
        "end_frame": 1200,
        "frames": 144,
        "duration_s": 6,
        "refs": ["ref_heroes_party.png", "ref_demon_king_seluan.png", "ref_velkra_lanternhold.png"],
        "color_note": "Act IV begins! Sun west 2.29deg 2330K, purple-grey haze #9A8290, violet flame #8A5CFF / Seluan head #9B6BFF core #E6D6FF. Heroes over-shoulder foreground, Seluan materializes 55m away!",
        "first_kf_prompt": (
            "Re-imagine the first input frame into a haunting 65mm live-action 35mm over-the-shoulder film still, matching exact camera height, exact left-to-right hero order in foreground, "
            "hexagonal stone plaza, stone arch bridge, and 160m-distant fortress gate on the right 1:1 using the heroes and fortress reference sheets. "
            "35mm over-the-shoulder shot from behind the four hooded/helmed heroes (strictly seen from behind, ZERO visible faces!) standing on the vast pale hexagonal-paved plaza "
            "(exact left-to-right order matching input frame: far-left tall veiled saffron-robed Siel holding the tall ring lens staff edge-on, small moss-hooded Ine beside Siel, "
            "center cream-armoured hooded Ria with crimson half-cape, center-right towering teal-and-bronze box-helmed Gorvan with tower shield), "
            "lit by low warm orange-gold western sunlight and faint violet bounce from ahead, facing east toward the colossal 40m hexagonal gate of Velkra Lanternhold on the right. "
            "START STATE: the huge hexagonal gate is filled with roaring violet fire (#8A5CFF), casting violet light across the plaza; the giant Demon King has NOT materialized yet."
        ),
        "last_kf_prompt": (
            "Re-imagine the first input frame into a spine-chilling 65mm live-action 35mm over-the-shoulder film still, matching exact slightly pushed-in framing, hero foreground, "
            "hexagonal plaza, bridge, reignited gate, and towering 7.2m Demon King silhouette 1:1 using the Seluan, heroes, and fortress reference sheets. "
            "END STATE: standing in imposing stillness on the pale hexagonal plaza ahead of the stone bridge is the freshly condensed 7.2-meter Demon King Seluan: "
            "humanoid giant 4x human height (normal proportionate arms reaching mid-thigh — NOT knee-length Siren Head arms!), long dark armored legs visible through the front slit of a 14m sweeping bell-shaped cloak "
            "tiled in 3,200 overlapping dark slate scales (#2C2A33) edged with faint violet glow, a regal high collar of 6 outward-curving iron ribs arching above his broad shoulders, "
            "a 0.4m dark neck gap topped by a 1.4m hexagonal open iron cage head containing swirling bright violet fire (#9B6BFF with #E6D6FF core), "
            "grasping a 9m twisted dark-iron staff in his right hand from which hangs a 3m chain carrying a glowing miniature hexagonal violet lantern censer. "
            "Behind him across the bridge (whose stone seams glow violet), the colossal hexagonal fortress gate flame has reignited. The four heroes' long dark shadows stretch eastward across the plaza stopping ~22m short of the giant."
        ),
        "i2v_prompt": (
            "Use the first image as the starting frame and the second image as the final frame. "
            "Single continuous unbroken 6-second 35mm over-the-shoulder shot from behind the four armored heroes on the sunlit hexagonal plaza, executing a tense slow 0.5-meter dolly-in during the second half. "
            "[0.0-1.5s] Starting at 0.5s the roaring violet flame inside the distant hexagonal fortress gate violently sucks inward, plunging the gate dark and turning the whole plaza purely golden-orange under the low setting sun. "
            "[1.5-4.0s] A rolling, billowing 4-meter-high ribbon of dense violet fire surges out of the gate and sweeps rapidly across the stone arch bridge toward the plaza, lighting the bridge seams violet and causing every shadow on the plaza to swing dynamically as the firelight approaches. "
            "[4.0-5.5s] Where the violet river halts on the plaza, the towering 7.2-meter Demon King Seluan condenses physically from the ground upward along a glowing violet-white crystallization edge: slate-scaled split bell cloak, six curving iron collar ribs, hexagonal iron cage head blazing with violet fire, 9m twisted staff and swaying lantern censer. "
            "[5.5-6.0s] Behind the newly materialized giant, the distant hexagonal fortress gate reignites with violet fire; the heroes' long shadows remain far short of him."
        ),
    },
    {
        "id": "S10",
        "title": "Shadow Fingers",
        "act": "IV",
        "start_frame": 1201,
        "end_frame": 1320,
        "frames": 120,
        "duration_s": 5,
        "refs": ["ref_heroes_party.png", "ref_demon_king_seluan.png"],
        "color_note": "ICONIC GRAPHIC TOP-DOWN SHOT! Pure two-color light: warm gold sunlight band (#F2B35B) west of Seluan, violet firelit band (#8A5CFF) east over bridge; 4 razor-sharp pitch-black shadow fingers inside gold band stopping 5.7m short of Seluan! Fixes §12.4 shadow map resolution!",
        "first_kf_prompt": (
            "Re-imagine the first input frame into an astonishing, razor-sharp 65mm live-action 90-degree vertical top-down overhead film still (Denis Villeneuve Dune graphic minimalism), "
            "matching the exact geometric layout, hexagonal paving grid, gold light corridor, violet light corridor, hero positions on the left, giant silhouette on the right, and exact shadow-finger gap 1:1! "
            "Locked 50mm bird's-eye view straight down from 165m above the pale salt-stone hexagonal-paved plaza at sunset: "
            "near the right stands the dark bell-shaped overhead silhouette of the 7.2m slate-scaled giant Seluan (casting a sharp corridor of warm golden-amber sunlight #F2B35B straight westward to the left edge "
            "where his body blocks the violet gate fire, and a vivid violet firelit band #8A5CFF stretching straight eastward across the stone bridge into darkness where his body blocks the setting sun). "
            "START STATE: on the left inside the golden band stand four tiny armored heroes casting FOUR razor-sharp, crisp, pitch-black elongated shadow fingers stretching eastward along the pale hexagonal flagstones "
            "toward the giant, with a clear ~11-meter sunlit gap of golden stone still separating the longest shadow finger tip from the giant's dark bell cloak hem."
        ),
        "last_kf_prompt": (
            "Re-imagine the first input frame into an astonishing, razor-sharp 65mm live-action 90-degree vertical top-down overhead film still, "
            "matching the exact static camera lock, hexagonal stone grid, gold-vs-violet dual-light corridors, giant position on the right, and narrowed shadow-finger gap 1:1! "
            "END STATE (identical locked overhead camera, 5 seconds later): the four tiny heroes on the left have stepped steadily forward 5 meters eastward inside the warm golden band; "
            "their four crisp pitch-black shadow fingers have crept noticeably closer across the pale hexagonal flagstones toward the dark bell-shaped giant on the right, "
            "narrowing the sunlit gap to roughly 5.7 meters — CRITICAL: NO shadow finger touches the giant's cloak yet! Clear golden stone still separates every black tip from his hem. "
            "East of the giant, the violet firelit corridor continues over the bridge into deep twilight darkness."
        ),
        "i2v_prompt": (
            "Use the first image as the starting frame and the second image as the final frame. "
            "Single continuous unbroken 5-second completely locked, motionless 90-degree overhead bird's-eye shot above the pale hexagonal-paved plaza — stark, hypnotic, graphic two-color live-action cinematography. "
            "[0.0-5.0s] The camera never moves a millimeter. On the left inside the warm golden sunlight corridor, the four tiny armored heroes march steadily forward at a calm measured pace (1 m/s); "
            "their four razor-sharp pitch-black shadow fingers glide smoothly and steadily rightward across the pale hexagonal flagstones toward the immobile dark bell-shaped giant on the right, cutting the sunlit gap in half while stopping clearly short of touching his cloak hem. "
            "The golden and violet light boundaries tremble subtly in unison with the slow 0.8 Hz breathing of the distant violet gate flame, and faint dust drifts gently rightward in the steady west wind."
        ),
    },
    {
        "id": "S11",
        "title": "Stillness and Contact",
        "act": "IV",
        "start_frame": 1321,
        "end_frame": 1512,
        "frames": 192,
        "duration_s": 8,
        "refs": ["ref_heroes_party.png", "ref_demon_king_seluan.png"],
        "color_note": "8s MASTERPIECE OF STILLNESS! Locked 37deg high side view looking down across hexagonal plaza (NO horizon sky, NO distant fortress visible!). 4 heroes LEFT, 7.2m Seluan RIGHT. Weathered pale salt-stone hex pavers bathed in moody violet twilight bounce (#8A5CFF) vs razor-sharp warm golden sunlight corridor (#F2B35B) with 4 pitch-black shadow fingers. Start: clear gap (~1m) + faint violet arc ward. End (f1512): identical locked camera, Siel raises ring lens, ward OFF, longest black shadow finger JUST touches Seluan's front cloak hem!",
        "first_kf_prompt": (
            "Re-imagine the first input frame into a monumental, hyper-photorealistic 65mm live-action 28mm high-side-angle film still, preserving its EXACT 37-degree downward locked camera angle "
            "(filling the entire frame with the vast weathered hexagonal stone plaza — NO open sky horizon, NO fortress added in background!), exact screen-left placement of the 4 tiny heroes, "
            "exact screen-right placement of towering 7.2m Seluan, exact horizontal golden sunlight band, and exact four crisp pitch-black shadow fingers 1:1! "
            "Transform the CG surfaces into tangible Denis Villeneuve Dune-grade real weathered hexagonal pale salt-stone flagstones etched with dust, grit, and natural imperfections, "
            "bathed in moody cinematic violet twilight firelight (#8A5CFF) across the wide plaza while a razor-straight corridor of rich warm golden sunset light (#F2B35B) runs horizontally from left to right. "
            "On the FAR LEFT stand the four tiny masked/hooded live-action heroes (kneeling bronze box-helmed Gorvan, hooded cream/crimson Ria holding her 71% warm-gold Dawnedge, saffron-robed Siel holding the ring lens staff low, tiny moss-hooded Ine). "
            "On the FAR RIGHT towers the motionless 7.2m live-action Demon King Seluan matching the Seluan reference sheet (3,200 dark slate-scale split bell cloak trailing right, 6 curving iron collar ribs, hexagonal iron cage head blazing violet fire, 9m twisted iron staff with hanging lantern censer). "
            "START STATE (before contact): a clear unmistakable golden stone gap STILL SEPARATES the tip of the longest black shadow finger from Seluan's dark cloak hem; a delicate glowing translucent curved violet arc ward glimmers softly right in front of Seluan."
        ),
        "last_kf_prompt": (
            "CRITICAL LOCKED-CAMERA TEMPORAL EDIT: Preserve the EXACT locked 37-degree downward camera angle, exact hexagonal flagstone grid, exact dark violet twilight lighting, "
            "exact warm golden sunlight corridor, exact 4 tiny heroes on the far left, and exact towering 7.2m Seluan on the far right from the START live-action frame pixel-for-pixel — "
            "DO NOT change the camera angle, DO NOT add a horizon sky or fortress! "
            "Apply ONLY these three surgical end-of-shot changes matching the Opus end-frame (f1512): "
            "1) On the far left, saffron-robed Siel has raised the circular 2.2m glass ring lens staff slightly higher in quiet readiness. "
            "2) The curved translucent violet arc ward in front of Seluan has completely vanished / switched OFF so the ground in front of his cloak is totally clear. "
            "3) In the center-right along the warm golden corridor, the tip of the longest pitch-black shadow finger (Ria's) has crept forward that final meter and NOW JUST BARELY TOUCHES the leading edge of Seluan's dark slate-scaled cloak hem! The other three shadow fingers still stop just short."
        ),
        "i2v_prompt": (
            "Use the first image as the starting frame and the second image as the final frame. "
            "Single continuous unbroken 8-second completely locked, motionless high side-angle 28mm shot — excruciating, hypnotic cinematic stillness with four small heroes on the left and the towering 7.2-meter bell-cloaked giant on the right. "
            "[0.0-7.8s] Utter stillness across the sunset plaza; camera locked dead-still. Only minimal hypnotic micro-motions exist: the three violet flames (gate, tower summit, giant's caged head) pulse slowly in unison; the giant's hanging lantern censer sways lazily, briefly flickering a translucent violet arc ward in front of him every 1.7 seconds (going completely dark after 7.0s); Ria's crimson wool cape flutters softly eastward; on the left, the saffron-robed figure raises the large glass ring lens staff with agonizing slowness; millimeter by millimeter, the four pitch-black shadow fingers inside the warm gold band creep rightward across the hexagonal flagstones, staying clearly short of the giant's cloak hem throughout the first 7.8 seconds. "
            "[7.8-8.0s] In the final 0.1 seconds of the shot, with the violet ward extinguished, the extreme tip of the longest pitch-black shadow finger finally glides across the last inch of golden stone and touches the leading hem of the giant's dark cloak."
        ),
    },
    {
        "id": "S12",
        "title": "Reaction",
        "act": "IV",
        "start_frame": 1513,
        "end_frame": 1608,
        "frames": 96,
        "duration_s": 4,
        "refs": ["ref_demon_king_seluan.png", "ref_heroes_party.png"],
        "color_note": "High reverse angle over Seluan's slate-scaled shoulders looking west down plaza toward 4 tiny heroes; violet pulse races back along black shadow; Ria's red cape flashes desaturated grey; Seluan slowly raises right arm; distant battlefield freezes.",
        "first_kf_prompt": (
            "Re-imagine the first input frame into a dramatic 65mm live-action 24mm high reverse-angle film still, matching exact camera vantage behind/above Seluan's caged head and shoulders, "
            "plaza perspective looking west, tiny 4 heroes below, and distant battlefield with black scorched corridor & rubble 1:1 using the Seluan and heroes reference sheets. "
            "High 24mm reverse angle looking down over the looming foreground silhouette of Demon King Seluan's hexagonal open iron cage head (blazing violet fire inside), "
            "six outward-curving iron collar ribs, and dark slate-scaled shoulders, gazing westward down the hexagonal plaza toward the four tiny armored heroes standing in the golden strip below. "
            "START STATE (instant of contact): Seluan's massive right arm is still lowered at his side; right where the longest pitch-black shadow finger touches his lower cloak hem, "
            "a sudden bright crackling violet energy pulse (#8A5CFF) has just ignited and begun shooting backward along the black shadow line toward the four heroes! "
            "Far away on the darkening western salt plain, the scorched black corridor, collapsed golem rubble, and sprawling battling armies stretch toward the dying orange horizon."
        ),
        "last_kf_prompt": (
            "Re-imagine the first input frame into a dramatic 65mm live-action 24mm high reverse-angle film still, matching exact slightly pushed-in framing, plaza geometry, "
            "distant scorched corridor, and horizon armies 1:1 using the Seluan and heroes reference sheets. "
            "END STATE (4 seconds later): Demon King Seluan has slowly raised his colossal right armored arm and 0.6m iron-knuckled hand upward to shoulder-high command height (~100 degrees) in terrifying slow majesty; "
            "down on the plaza, the violet pulse has struck the four flinching tiny heroes (Ria's normally crimson half-cape momentarily desaturated to ghostly ash-grey!) and a stark 1.2m-wide strip of "
            "colourless monochrome ash-grey drained stone (#8C8C8C) is beginning to creep westward along the shadow line from Seluan's cloak hem; "
            "far across the darkening salt plain, every distant golem and thousands of Faded soldiers have frozen completely motionless, all turned silently to face the plaza."
        ),
        "i2v_prompt": (
            "Use the first image as the starting frame and the second image as the final frame. "
            "Single continuous unbroken 4-second 24mm high reverse-angle shot pushing smoothly forward by 1 meter from behind and above the towering Demon King's caged violet-fire head and slate-scaled shoulders looking west down the plaza. "
            "[0.0-1.3s] Instantly from 0.0s a bright crackling wave of violet light races rapidly backward down the longest pitch-black shadow finger along the hexagonal plaza seams toward the four tiny heroes; at 1.29s the pulse hits the swordswoman, causing her crimson half-cape to flash desaturated ash-grey as all four heroes visibly flinch. "
            "[1.0-2.5s] With terrifying colossal weight, the Demon King slowly lifts his massive dark right arm upward to a commanding raised gesture as a colourless grey strip of stone-drain begins creeping outward from his hem. "
            "[2.0-4.0s] An invisible shockwave of absolute command sweeps outward across the darkening distant battlefield, causing the far-off stone golems and sprawling horde to halt dead in their tracks and turn silently toward the plaza."
        ),
    },
    {
        "id": "S13",
        "title": "Half-Sunk Sun",
        "act": "IV",
        "start_frame": 1609,
        "end_frame": 1728,
        "frames": 120,
        "duration_s": 5,
        "refs": ["ref_heroes_party.png"],
        "color_note": "180mm f/2.8 ground telephoto, shallow DoF! 4 PURE BLACK backlit silhouettes against HUGE half-sunk deep orange sun on dark western ridge; sun sits BETWEEN Gorvan's shield and Ria's raised sword at chest height; sword 76% warm gold (#F2B35B/#FFD27A, hilt grey, NO white-gold!); grey drain creeping along bottom.",
        "first_kf_prompt": (
            "Re-imagine the first input frame into an unforgettable, Oscar-worthy 65mm live-action 180mm f/2.8 telephoto film still (pure Greig Fraser / Dune sunset iconography), "
            "matching exact telephoto compression, giant half-sunk orange solar disc size and position, exact left-to-right hero silhouettes, and foreground plaza 1:1 "
            "using the heroes reference sheet. "
            "Locked ground-level 180mm f/2.8 telephoto shot with shallow depth of field looking straight west across the plaza: "
            "four stark, razor-edged PURE BLACK silhouettes of the hooded/helmed heroes stand across the deep glowing burnt-orange sky (exact left-to-right order matching input frame): "
            "on the LEFT, towering box-helmed Gorvan standing behind his massive tall hexagonal bronze tower shield; "
            "EXACTLY in the center-left gap between Gorvan's shield and Ria's upright blade rests the blazing half-sunk orange SUN DISC (~52% visible above the dark purple-black western ridge #2A2630); "
            "CENTER-RIGHT, hooded Ria gripping Dawnedge upright vertically — the crystal blade glows warm amber-gold (#F2B35B -> #FFD27A) along 76% of its length from the tip while the lower grip/hilt remains dark matte grey (STRICT: NOT pure white-gold yet!); "
            "RIGHT, tall veiled Siel with tilted ring lens staff and small hooded Ine on far right. "
            "Thick atmospheric heat shimmer ripples across the dark horizon where distant frozen armies form a thin shadowy band; along the bottom-right foreground of the hexagonal stone plaza, "
            "a stark desaturated monochrome ash-grey strip of drained colour (#8C8C8C) creeps diagonally toward the heroes' boots."
        ),
        "last_kf_prompt": (
            "Re-imagine the first input frame into the exact matching 65mm live-action 180mm f/2.8 telephoto film still 5 seconds later — identical locked camera, "
            "identical four stark pure-black backlit hero silhouettes framed around the sun disc (NO visible faces!), with ONLY subtle ticking-clock progression: "
            "1) The huge deep-orange sun disc resting on the dark western ridge has sunk slightly lower (now ~47% visible above the ridge, deeper burnt-amber light). "
            "2) Dawnedge remains warmly glowing gold along ~76% of its blade (hilt still dark grey, NO pure white-gold yet!). "
            "3) Along the out-of-focus foreground hexagonal flagstones at the bottom edge of frame, the colourless ash-grey drained stone strip has crept noticeably closer toward Ria's feet through the subtle heat shimmer."
        ),
        "i2v_prompt": (
            "Use the first image as the starting frame and the second image as the final frame. "
            "Single continuous unbroken 5-second completely locked, silent, majestic ground-level 180mm f/2.8 telephoto shot with shallow depth of field. "
            "[0.0-5.0s] The four armored heroes stand as stark, unmoving black silhouettes framed against the colossal half-sunk deep-orange sun resting on the dark western ridge directly between the tall tower shield and the raised glowing gold-tipped sword. "
            "Subtle organic motion only: shimmering heat waves ripple lazily along the distant ridge and frozen silhouette armies; Ria's wool half-cape and Siel's saffron veil flutter gently in the steady west breeze; "
            "the huge orange sun sinks imperceptibly lower behind the dark ridge from half-visible to slightly below half, while along the lower foreground flagstones the silent colourless grey drain creeps inexorably closer toward the heroes' boots."
        ),
    },
    {
        "id": "S14",
        "title": "The Relay",
        "act": "V",
        "start_frame": 1729,
        "end_frame": 1872,
        "frames": 144,
        "duration_s": 6,
        "refs": ["ref_heroes_party.png"],
        "color_note": "ACT V TURNING POINT! Deep indigo dusk shadows #14121F on violet-lit plaza; optical relay: Sun (left) -> Gorvan's planted bronze shield -> Siel's 2.2m glass ring lens -> Dawnedge tip! START: 76% warm gold. END (after f1817 / 3.67s): FIRST APPEARANCE OF PURE WHITE-GOLD #FFF3D6!",
        "first_kf_prompt": (
            "Re-imagine the first input frame into a moody, chiaroscuro 65mm live-action 50mm side-view film still (low-key -0.8 EV exposure, deep indigo dusk shadows), "
            "matching exact south-side left-to-right blocking of all four heroes and optical relay geometry 1:1 using the heroes reference sheet. "
            "Locked 50mm medium-wide side view on the dark violet-tinted hexagonal stone plaza under a dusky lavender-peach horizon in deep twilight shadows (#14121F) "
            "(exact left-to-right order matching input frame): far-left, small moss-hooded Ine standing watch; center-left, hooded cream-and-gold armored Ria (crimson half-cape) holding Dawnedge aloft "
            "(blade glowing warm amber-gold along 76% of its length, hilt dark grey — STRICT: NOT pure white-gold yet!); "
            "center, tall saffron-robed veiled Siel holding the colossal 2.2-meter clear glass circular ring lens tilted diagonally in front of them; "
            "center-right, towering bronze box-helmed Gorvan kneeling solidly on the flagstones, planting his curved convex bronze tower shield angled backward toward Siel's lens to catch the dying western sunbeam from the left! "
            "START STATE: the optical relay is locking into alignment; zero visible human faces."
        ),
        "last_kf_prompt": (
            "Re-imagine the first input frame into a breathtaking, transcendent 65mm live-action 50mm side-view film still (identical locked camera, deep indigo shadows #14121F), "
            "matching exact hero positions left-to-right (Ine far-left, Ria center-left, Siel's huge tilted circular glass ring lens center, kneeling Gorvan & planted bronze shield center-right) 1:1 — "
            "capturing the CLIMACTIC FIRST BLOOM OF PURE WHITE-GOLD (#FFF3D6)! "
            "END STATE (after f1817 full 100% charge): a blazing golden shaft of dying sunlight from the left strikes kneeling Gorvan's tilted convex bronze shield on the right, "
            "ricochets steeply upward-left right through the center of Siel's massive tilted 2.2m circular glass ring lens, and focuses directly onto the raised tip of Ria's crystal sword Dawnedge on center-left! "
            "A charred dark scorch streak lies across the hexagonal stone floor beneath; all 100% of Dawnedge from tip down to hilt has erupted into a blinding, transcendent PURE WHITE-GOLD luminescence (#FFF3D6) — "
            "the very first pure white-gold light in the entire film — throwing brilliant white-gold rim highlights across the glass ring, cream armor, and hammered bronze against the deep indigo darkness! ZERO visible faces, NO lens-flare streaks."
        ),
        "i2v_prompt": (
            "Use the first image as the starting frame and the second image as the final frame. "
            "Single continuous unbroken 6-second completely locked 50mm medium-wide side shot on the deep-indigo violet-lit hexagonal plaza — rich chiaroscuro where the ONLY bright highlights are the optical sunlight relay beam and the charging sword. "
            "[0.0-1.67s] Kneeling box-helmed Gorvan on center-right drives his convex bronze mirror shield firmly into the flagstones; a sharp shaft of last sunlight from the left ricochets off the bronze shield face up through veiled Siel's colossal 2.2-meter tilted glass ring lens in the center, projecting a searing focal spot that drags across the dark stone floor scorching a smoking line. "
            "[1.4-2.2s] Siel smoothly pivots the glass ring lens staff, guiding the concentrated golden focal beam upward along the blade of Ria's raised crystal sword on center-left straight onto its tip. "
            "[1.67-3.67s] Fed by the blazing focused beam, intense warm gold pours down from tip to hilt, charging the crystal sword from 76% to 100%. "
            "[3.67-6.0s] At 3.67s the fully charged sword suddenly blooms into dazzling, transcendent PURE WHITE-GOLD radiance (#FFF3D6) blazing like a captive star at the blade tip while luminous motes drift gently east."
        ),
    },
    {
        "id": "S15",
        "title": "The Decision",
        "act": "V",
        "start_frame": 1873,
        "end_frame": 1968,
        "frames": 96,
        "duration_s": 4,
        "refs": ["ref_heroes_party.png", "ref_demon_king_seluan.png", "ref_velkra_lanternhold.png"],
        "color_note": "CLIMAX! Heroes LEFT, 7.2m Seluan RIGHT beside hex gate at sunset (m -> 0). White-gold Dawnedge (#FFF3D6) clashes against Seluan's 9m staff @2.00s (f1921) -> gold-vs-violet arc, blinding white flash, shockwave dust ring -> fade to black in conform!",
        # Special extraction override: Opus's S15_last is pure black (f1968), so extract peak clash arc frame (local f54) for S15_last_live!
        "last_extract_local_frame": 54,
        "first_kf_prompt": (
            "Re-imagine the first input frame into an explosive 65mm live-action 24mm low-angle climax film still, matching exact south-side plaza geometry "
            "(heroes on LEFT, towering 7.2m Seluan on RIGHT beside the colossal violet-lit hexagonal fortress gate) 1:1 using all three reference sheets. "
            "Low 24mm wide angle at the exact final seconds of sunset in deep indigo-violet twilight: "
            "on the LEFT, hooded Ria in cream-and-gold armor crouches poised to launch forward gripping her blazing PURE WHITE-GOLD (#FFF3D6) fully-charged sword Dawnedge, "
            "beside moss-hooded archer Ine loosing a gleaming mirror-tipped arrow streaking rightward across the plaza; "
            "on the RIGHT towers 7.2m Demon King Seluan in his slate-scaled bell cloak, 6 curving iron collar ribs, violet-fire caged head, 9m twisted iron staff, and glowing hanging lantern censer "
            "protected by a curved shimmering translucent violet arc ward; the colossal hexagonal fortress gate blazes violet in the background. ZERO visible faces."
        ),
        "last_kf_prompt": (
            "Re-imagine the first input frame into a cataclysmic 65mm live-action 24mm low-angle climax-impact film still, matching the exact panned right-ward framing "
            "of the collision between Ria and towering 7.2m Seluan beside the hexagonal fortress gate 1:1 using all three reference sheets. "
            "PEAK IMPACT STATE (exact moment of sunset collision, f1921): on the right in front of the colossal fortress gate, Seluan's severed hanging lantern censer lies shattered on the hexagonal stone "
            "with broken shards of the violet arc ward dissipating; streaking in from the left across the plaza are glowing golden footprints every 2.5m and three translucent fading golden-white motion afterimages of Ria; "
            "at the point of collision, hooded Ria slams her incandescent PURE WHITE-GOLD (#FFF3D6) sword Dawnedge squarely into the towering Demon King's lowered 9-meter twisted iron staff! "
            "A blinding supernova-bright white-gold versus violent violet plasma shock-arc erupts at blade contact, blowing a massive radial ring of sunlit white-gold dust outward across the flagstones "
            "as all three violet flames (Seluan's caged head, the hexagonal gate behind, the upper tower) recoil and gutter wildly!"
        ),
        "i2v_prompt": (
            "Use the first image as the starting frame and the second image as the final frame. "
            "Single continuous unbroken 4-second low-angle 24mm wide climax shot panning smoothly slightly rightward as the action erupts across the twilight plaza. "
            "[0.0-1.0s] An arrow loosed from the left flashes across the dark plaza; at 0.92s it severs the iron chain holding the Demon King's hanging lantern censer. "
            "[1.0-2.0s] As the severed lantern plummets and shatters the translucent violet arc ward on impact at 1.75s, the hooded swordswoman explodes left-to-right across the plaza in a blinding superhuman dash (Sunstep), scorching glowing golden footprints across the flagstones and trailing three luminous golden-white afterimages. "
            "[2.0-4.0s] At 2.00s as the last sliver of sun dies, her blazing pure white-gold sword crashes squarely into the 7.2-meter Demon King's lowered 9-meter staff: a cataclysmic gold-versus-violet energy arc and blinding pure white-gold flash erupt, blasting a colossal radial shockwave ring of dust outward across the plaza while the violet flames in the giant's caged head and massive fortress gate behind thrash and gutter violently."
        ),
    },
    {
        "id": "S16",
        "title": "4.6 Minutes Later",
        "act": "V",
        "start_frame": 1969,
        "end_frame": 2112,
        "frames": 144,
        "duration_s": 6,
        "refs": ["ref_velkra_lanternhold.png"],
        "color_note": "POST-SUNSET TWILIGHT (+1 EV)! Deep blue-indigo shadow #14121F over plain & lower fortress (z < 258m); ONLY upper onion ribs (z > 258m) still catch pale gold sunlight above a razor-sharp shadow line! Golden crack races up from gate -> flares 3x crossing sunlight boundary -> hits top hex lantern cage -> violet flame thrashes wildly (ambiguity preserved!).",
        # Special extraction override: Opus's S16_first (f1969) and S16_last (f2112) are pure black fades! Extract crisp visible local f20 and local f120!
        "first_extract_local_frame": 20,
        "last_extract_local_frame": 120,
        "first_kf_prompt": (
            "Re-imagine the first input frame into a haunting, poetic 65mm live-action 80mm twilight telephoto film still, matching exact distant fortress framing, "
            "sharp horizontal altitude shadow line at z=258m, frozen armies on the dark salt plain, and distant black scorched corridor 1:1 using the fortress reference sheet. "
            "Locked distant 80mm telephoto view of the colossal 440m 24-rib onion-cage basalt fortress Velkra Lanternhold 4.6 minutes after sunset: "
            "the entire vast salt plain below, the distant straight black scorched corridor, and the two massive motionless armies standing frozen facing the fortress are drowned in deep blue-indigo post-sunset shadow (#14121F). "
            "The lower 258 meters of the fortress drum and stone ribs sit in cold indigo shadow, while ONLY the uppermost curving ribs, inner needle tips, and hexagonal summit lantern cage above a razor-sharp horizontal light line "
            "still catch the last dying pale-gold sunlight in the high atmosphere! "
            "START STATE (before the crack climbs): the hexagonal base gate still burns violet and the summit lantern cage burns violet calmly; no golden fracture has begun climbing the stone ribs yet. STRICT: 24-rib onion dome ONLY, NO burning eye."
        ),
        "last_kf_prompt": (
            "Re-imagine the first input frame into a breathtaking, ambiguous 65mm live-action 80mm twilight telephoto climax-finale film still, matching the EXACT SAME locked 80mm camera framing, "
            "frozen dark armies, deep blue-indigo twilight plain, and razor-sharp z=258m golden upper-sunlight altitude boundary 1:1. "
            "END STATE (peak golden fracture reaching summit): starting from the dark hexagonal west gate at the fortress base, a jagged, blazing incandescent golden fracture/crack (#FFD27A -> #FFF3D6) "
            "has torn straight upward through the dark basalt drum and soaring curving ribs — flaring three times brighter with brilliant luminous gold above the z=258m sunlit altitude line all the way into the hexagonal lantern cage at 420m! "
            "Inside the summit hexagonal iron cage, the violet flame is thrashing and convulsing violently against the blinding gold breach — ambiguously caught mid-struggle (do NOT show it fully extinguished!). "
            "Deep blue twilight sky, frozen armies far below, stark emotional grandeur."
        ),
        "i2v_prompt": (
            "Use the first image as the starting frame and the second image as the final frame. "
            "Single continuous unbroken 6-second completely locked distant 80mm telephoto shot of the colossal 440-meter 24-rib onion-cage basalt fortress in deep blue post-sunset twilight. "
            "[0.0-1.0s] Silent frozen stillness: the vast plain and two massive armies stand utterly motionless in deep blue shadow while only the upper fortress ribs above a sharp horizontal shadow boundary glow in pale dying gold. "
            "[1.0-3.0s] At 1.0s a bright jagged golden crack erupts out of the hexagonal base gate and races rapidly upward through the shadowed basalt stone and ribs like lightning splitting stone. "
            "[3.0-4.0s] At 3.0s as the ascending golden crack crosses the sharp horizontal sunlit boundary high on the fortress, it suddenly flares three times brighter in brilliant white-gold, rocketing straight up into the hexagonal lantern cage at the 420m summit by 4.0s. "
            "[4.0-6.0s] Reaching the top cage, the violet summit flame thrashes, bucks, and flares violently in golden-violet turmoil — never revealing whether the violet fire dies or survives as the shot holds steady in deep twilight."
        ),
    },
]

SHOTS_BY_ID = {s["id"]: s for s in SHOTS}
assert sum(s["frames"] for s in SHOTS) == TOTAL_FRAMES, "Frame count mismatch!"
assert sum(s["duration_s"] for s in SHOTS) == 88, "Duration sum mismatch!"
