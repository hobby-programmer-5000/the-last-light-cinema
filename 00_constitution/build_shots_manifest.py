#!/usr/bin/env python3
"""Builds the machine-readable 00_constitution/shots_manifest.json from verified Opus draft slices
and source_prompt_pack.md §4/§8/§11."""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
SLICE_DIR = BASE / "00_source_slices"
REFS_DIR = BASE / "00_constitution" / "refs"
OUT_PATH = BASE / "00_constitution" / "shots_manifest.json"

LIVE_STYLE = (
    "Live-action 65mm anamorphic theatrical cinema still/shot (Denis Villeneuve Dune / Roger Deakins dusk realism), "
    "real weathered basalt, hammered bronze, worn wool and linen, volumetric salt dust and smoke, filmic AgX contrast, "
    "subtle 65mm grain, soft bloom, NO artificial lens-flare streaks. Setting: Grauven Saltmarch dried sea bed at the "
    "last minutes of an autumn equinox sunset; sun sets due west casting long raking shadows east; steady 6 m/s west "
    "wind leans capes, banners, smoke, and dust east. Two light sources: warm gold sunlight (#F2B35B) vs colour-eating "
    "violet firelight (#8A5CFF). All human faces concealed by hoods, box-helm, veil, or pure silhouette; NO visible hair."
)

NEGATIVE = (
    "visible faces, hair, text, subtitles, logos, watermarks, modern objects, guns, glass windows, eye-shaped towers, "
    "a single black spike tower, a burning eye on a tower, gothic cathedral, floating castle, crown spires, fairy-tale "
    "turrets, ray-burst sun emblems, Siren-Head-like creatures, knee-length arms on the giant, Souls-style bosses, Sauron, "
    "lens flare streaks, extra limbs, characters looking at the camera, daylight blue sky, rain, snow."
)

REFS = {
    "fortress": str(REFS_DIR / "ref_velkra_lanternhold.png"),
    "heroes": str(REFS_DIR / "ref_heroes_party.png"),
    "seluan": str(REFS_DIR / "ref_demon_king_seluan.png"),
    "golem_faded": str(REFS_DIR / "ref_golem_faded_army.png"),
}

SHOTS_DATA = [
    {
        "shot_id": "S01", "title_en": "Ignition", "title_ko": "점화", "act": "Act I",
        "start_frame": 1, "end_frame": 144,
        "solar": {"m_start": 24.03, "m_end": 23.93, "altitude_deg": 7.24, "kelvin": 3400},
        "dawnedge_charge": {"start": 0.0, "end": 0.0, "allow_white_gold": False},
        "camera": {"pos": [-4100, -300, 40], "target": [395, 0, 210], "lens_mm": 135, "motion": "slow push-in 18m with subtle tilt-up, locked horizon", "motion_blur": False},
        "style_refs": [REFS["fortress"]],
        "persistent_scars_visible": [],
        "visual_blocking_notes": "Dead-center 440m 24-rib onion basalt fortress on flat pale salt plain, lavender-to-peach dusk sky, tiny cream army bars along bottom horizon. Violet seam runs down ribs f40-133, salt-crows burst off ribs, hexagonal gate ignites violet at f134.",
        "key_events": [
            {"frame": 40, "local_frame": 40, "rel_s": 1.625, "event": "Hexagonal summit lantern ignites violet; downward violet rib seams begin (98 m/s)"},
            {"frame": 72, "local_frame": 72, "rel_s": 2.958, "event": "Flocks of dark salt-crows burst off stone ribs as violet seams descend"},
            {"frame": 134, "local_frame": 134, "rel_s": 5.542, "event": "Western hexagonal gate fills with living violet flame"}
        ],
        "prompt_en": (
            "Extreme telephoto establishing shot across a pale salt plain at dusk. On the horizon, 4.5 km away, a colossal "
            "onion-shaped cage of 24 dark basalt stone ribs rising from a massive drum fortress, 440 m tall, a hexagonal lantern "
            "cage at its top. Atmospheric haze, lavender-to-peach sky, sun behind the camera low in the west. The lantern ignites "
            "violet; a violet glowing seam runs down every rib like liquid light; flocks of dark salt-crows burst off the ribs as "
            "the seam passes them; at the very end a violet flame fills the hexagonal gate at the base. Tiny cream-coloured army "
            "blocks along the bottom of frame. Slow push-in, locked horizon, anamorphic 2.39:1."
        ),
    },
    {
        "shot_id": "S02", "title_en": "Empty Blade", "title_ko": "빈 칼", "act": "Act I",
        "start_frame": 145, "end_frame": 288,
        "solar": {"m_start": 22.0, "m_end": 21.9, "altitude_deg": 6.74, "kelvin": 3292},
        "dawnedge_charge": {"start": 0.0, "end": 0.004, "allow_white_gold": False},
        "camera": {"pos": [-981, -32.5, 1.3], "target": [-1100, -26.5, 12.6], "lens_mm": 28, "motion": "static behind heroes f145-210, then crane up to (-975,-40,45) tilting down over shield blocks f211-288", "motion_blur": True},
        "style_refs": [REFS["heroes"]],
        "persistent_scars_visible": [],
        "visual_blocking_notes": "Backlit behind 4 heroes facing low western sun (left-to-right: Ine, Siel holding vertical ring lens edge-on, Ria drawing Dawnedge, Gorvan far right with huge tower shield). Long shadows stretch toward camera. From f211 crane rises 45m revealing square bronze shield blocks & pike blocks glinting gold.",
        "key_events": [
            {"frame": 148, "local_frame": 4, "rel_s": 0.125, "event": "Ria draws matte-grey Dawnedge from back scabbard, swings right and raises 35-45 deg to sun (f148-168)"},
            {"frame": 196, "local_frame": 52, "rel_s": 2.125, "event": "First tiny golden star spark ignites at sword tip (charge 0.004)"},
            {"frame": 211, "local_frame": 67, "rel_s": 2.750, "event": "Camera cranes up 45m revealing wave of convex bronze mirror shields raising overhead"}
        ],
        "prompt_en": (
            "Backlit wide shot from behind four armoured heroes standing on a salt plain, facing a low setting sun in the "
            "west; in front of them a vast army in square blocks raises convex bronze mirror shields overhead, row by row from the "
            "back, flashing in the sun. The hooded swordswoman draws a long matte-grey crystal sword from her back, swings it out to "
            "her right and lifts it toward the sun disc; a tiny first spark of gold ignites at the very tip. A tall square-helmed "
            "shield bearer, a robed figure with a staff carrying a large ring lens held edge-on, a small hooded archer. Long shadows "
            "stretch toward the camera. Then the camera cranes up 45 m and tilts down over glinting shield blocks and banners "
            "leaning east in the wind."
        ),
    },
    {
        "shot_id": "S03", "title_en": "Spillover", "title_ko": "쏟아짐", "act": "Act II",
        "start_frame": 289, "end_frame": 384,
        "solar": {"m_start": 18.0, "m_end": 17.93, "altitude_deg": 5.74, "kelvin": 3075},
        "dawnedge_charge": {"start": 0.15, "end": 0.16, "allow_white_gold": False},
        "camera": {"pos": [-270, -840, 60], "target": [105, -110, 22], "lens_mm": 135, "motion": "locked telephoto with 0.05 deg handheld micro-drift", "motion_blur": False},
        "style_refs": [REFS["golem_faded"], REFS["fortress"]],
        "persistent_scars_visible": [],
        "visual_blocking_notes": "Curving canyon rim across lower-middle frame; massive dark basalt fortress drum with vertical violet seams towers on screen-right; flood of stooped charcoal Faded humanoids pours over rim toward left while 5 angular basalt golems heave upward from head to shoulders.",
        "key_events": [
            {"frame": 289, "local_frame": 1, "rel_s": 0.0, "event": "Faded horde spills over western canyon rim; 5 basalt golem heads appear"},
            {"frame": 384, "local_frame": 96, "rel_s": 3.958, "event": "All 5 18m golems heave shoulder-high over canyon edge"}
        ],
        "prompt_en": (
            "Telephoto view of a canyon rim curving across the frame at dusk; a flood of stooped charcoal-skinned humanoids "
            "with glowing violet cracks pours over the rim onto a pale salt plain; five 18 m golems made of angular basalt boulders "
            "bound by violet chain hearts heave themselves up over the edge; behind them the curved wall of a giant fortress drum "
            "with a violet-lit hexagonal gate. Dusty amber haze, slight handheld drift."
        ),
    },
    {
        "shot_id": "S04", "title_en": "Concentration", "title_ko": "집광", "act": "Act II",
        "start_frame": 385, "end_frame": 504,
        "solar": {"m_start": 16.5, "m_end": 16.42, "altitude_deg": 5.36, "kelvin": 2994},
        "dawnedge_charge": {"start": 0.25, "end": 0.27, "allow_white_gold": False},
        "camera": {"pos": [-160, -345, 58], "target": [-177, 0, 0], "lens_mm": 35, "motion": "locked elevated behind mirror dishes; 0.1 deg camera tremor at f409", "motion_blur": True},
        "style_refs": [REFS["golem_faded"]],
        "persistent_scars_visible": ["scorched_corridor_created_here"],
        "visual_blocking_notes": "Dark bronze backs of concave 10m mirror dishes across bottom edge of frame overlooking dusty salt plain; at f409 dishes pivot together firing 12 blazing warm-gold converging sunbeams onto one searing spot sweeping right-to-left across the Faded horde, carving a 24m black scorched corridor; smoke plume leans east.",
        "key_events": [
            {"frame": 409, "local_frame": 25, "rel_s": 1.0, "event": "12 bronze mirror dishes slew in unison; 12 sunbeams converge and sweep right-to-left at 102 m/s"},
            {"frame": 457, "local_frame": 73, "rel_s": 3.0, "event": "Struck Faded erupt into white salt powder leaving black 24m scorched corridor"},
            {"frame": 489, "local_frame": 105, "rel_s": 4.333, "event": "Converged sunbeams fade out over 10 frames (f479-489) leaving smoke leaning east"}
        ],
        "prompt_en": (
            "From behind and above a battery of twelve 10 m concave mirror dishes of polished bronze facets on a cliff-top "
            "plateau, at dusk. The dishes turn in unison and twelve blazing sunbeams converge onto one white-hot spot on the plain "
            "below, which sweeps right to left across a horde of dark figures; where it passes, figures burst into white powder "
            "and leave a straight scorched black corridor 24 m wide; smoke leans east. The beams fade over the last half second."
        ),
    },
    {
        "shot_id": "S05", "title_en": "Collision", "title_ko": "격돌", "act": "Act II",
        "start_frame": 505, "end_frame": 720,
        "solar": {"m_start": 15.0, "m_end": 14.85, "altitude_deg": 4.99, "kelvin": 2913},
        "dawnedge_charge": {"start": 0.35, "end": 0.40, "allow_white_gold": False},
        "camera": {"pos": [-347, -240, 120], "target": [-340, 120, 0], "lens_mm": 35, "motion": "slow continuous aerial crane orbit around (-347,0) r=240m z=120m azimuth -110 to -74 deg (4 deg/s)", "motion_blur": True},
        "style_refs": [REFS["golem_faded"]],
        "persistent_scars_visible": ["scorched_corridor"],
        "visual_blocking_notes": "High aerial view over amber salt battlefield: neat cream/bronze rectangular Compact blocks on left, sprawling charcoal Faded horde on right split horizontally by the dark black scorched corridor in lower-right. Translucent dust blooms only along contact line (f529), northern cavalry wedge hits flank (f625), two 18m golems stride on right casting long east shadows.",
        "key_events": [
            {"frame": 529, "local_frame": 25, "rel_s": 1.0, "event": "Compact front line and Faded horde collide at center; dust blooms outward at 6.2 m/s"},
            {"frame": 625, "local_frame": 121, "rel_s": 5.0, "event": "Northern cavalry wedge strikes flank (-330,+260) trailing dust"}
        ],
        "prompt_en": (
            "High aerial crane orbit over a vast salt plain battlefield at dusk: on the left, square blocks of cream and "
            "bronze infantry and pikes; on the right, a sprawling dark horde with violet cracks; a straight black scorched corridor "
            "splits the horde. The two lines collide at the centre and translucent dust rises only where they touch, spreading "
            "outward along the front. A wedge of cavalry trailing dust strikes the northern flank. Two 18 m stone golems stride "
            "through the horde casting long shadows. Slow continuous orbit, warm amber haze."
        ),
    },
    {
        "shot_id": "S06", "title_en": "Smoke & Flare", "title_ko": "연기와 섬광", "act": "Act III",
        "start_frame": 721, "end_frame": 840,
        "solar": {"m_start": 11.0, "m_end": 10.92, "altitude_deg": 3.99, "kelvin": 2696},
        "dawnedge_charge": {"start": 0.44, "end": 0.44, "allow_white_gold": False},
        "camera": {"pos": [-252, 0.5, 1.6], "target": [-260, 0.5, 1.2], "lens_mm": 40, "motion": "backward tracking at 6 m/s in front of running heroes (-252 to -222)", "motion_blur": True},
        "style_refs": [REFS["heroes"]],
        "persistent_scars_visible": ["scorched_corridor"],
        "visual_blocking_notes": "Heroes sprinting straight toward camera along black scorched corridor (left-to-right: Gorvan with golden-rimmed convex shield, Ria in cowl + red half-cape + sword at 44% gold charge, Siel carrying tall vertical 2.2m ring lens, Ine on right loosing flare arrow upward). Towering dark brown smoke pillar swallows sun behind them at f751; cold white flare lights smoke from within at f781.",
        "key_events": [
            {"frame": 751, "local_frame": 31, "rel_s": 1.25, "event": "Massive brown smoke column swallows low sun; Dawnedge charge stalls at 0.44"},
            {"frame": 778, "local_frame": 58, "rel_s": 2.375, "event": "Ine looses flare arrow upward into smoke"},
            {"frame": 781, "local_frame": 61, "rel_s": 2.50, "event": "Cold white (#F4F1FF) 4-point star flare bursts inside smoke column"}
        ],
        "prompt_en": (
            "Tracking backward in front of four armoured heroes running straight toward the camera along a scorched black "
            "corridor through a battlefield; a towering column of brown smoke behind them swallows the setting sun and the light "
            "drops. The small archer looses an arrow upward into the smoke and a cold white star-shaped flare bursts inside the "
            "smoke column, lighting it from within. Silhouettes, dust, motion blur, low amber light."
        ),
    },
    {
        "shot_id": "S07", "title_en": "First Proof", "title_ko": "첫 증명", "act": "Act III",
        "start_frame": 841, "end_frame": 960,
        "solar": {"m_start": 8.5, "m_end": 8.42, "altitude_deg": 3.36, "kelvin": 2560},
        "dawnedge_charge": {"start": 0.44, "end": 0.48, "allow_white_gold": False},
        "camera": {"pos": [-55, -10, 0.6], "target": [-30, -6, 6], "lens_mm": 28, "motion": "low ground locked f841-896, then fast whip tilt-up f897-911 to (-27,0,11)", "motion_blur": True},
        "style_refs": [REFS["golem_faded"], REFS["heroes"], REFS["fortress"]],
        "persistent_scars_visible": ["scorched_corridor", "golem_g1_rubble_created_f955"],
        "visual_blocking_notes": "Low ground wide angle: massive 18m angular basalt-boulder Golem G1 left-center with glowing violet chain heart, colossal ribbed fortress behind; tiny Siel/Ria/Ine center-foreground while Gorvan at lower-right angles bronze tower shield firing a tight diagonal golden sunbeam right into Golem's chest heart (f896); chains glow incandescent and shatter boulders outward at f955.",
        "key_events": [
            {"frame": 875, "local_frame": 35, "rel_s": 1.417, "event": "Golem G1 slams fist into salt ground in front of heroes, then rears up (heart at z=12m)"},
            {"frame": 896, "local_frame": 56, "rel_s": 2.292, "event": "Gorvan reflects dazzling golden sunbeam from lower-right into Golem's violet chain heart"},
            {"frame": 955, "local_frame": 115, "rel_s": 4.750, "event": "24 chain links snap; 30 angular basalt boulders burst outward and collapse"}
        ],
        "prompt_en": (
            "Low wide angle from the ground: an 18 m golem of dark angular basalt boulders bound by a glowing violet chain "
            "heart slams its fist into the ground in front of three small heroes, then rears up; a shield bearer tilts a polished "
            "bronze mirror shield and a dazzling reflected sunbeam crosses the frame into the golem's chained heart; the camera "
            "whips up as the chain links glow white one by one, the golem shudders, the chains snap and boulders burst outward. "
            "Behind: the colossal stone-rib cage fortress with needle towers, violet seams. Dusk, motion blur."
        ),
    },
    {
        "shot_id": "S08", "title_en": "Threshold", "title_ko": "문턱", "act": "Act III",
        "start_frame": 961, "end_frame": 1056,
        "solar": {"m_start": 6.0, "m_end": 5.93, "altitude_deg": 2.74, "kelvin": 2425},
        "dawnedge_charge": {"start": 0.50, "end": 0.57, "allow_white_gold": False},
        "camera": {"pos": [-36, -7.5, 1.7], "target": [395, 0, 200], "lens_mm": 18, "motion": "3/4 walk beside heroes 1.5s then sweeping crane up to (-26,-6,14) revealing full 440m fortress", "motion_blur": True},
        "style_refs": [REFS["fortress"], REFS["heroes"]],
        "persistent_scars_visible": ["golem_g1_rubble"],
        "visual_blocking_notes": "Wide 18mm tracking beside 4 heroes (Ine, Siel with tall circular ring lens, Ria, Gorvan) stepping past dark basalt golem rubble onto violet-lit hexagonal Threshold Plaza; sun returns (charge 0.57); crane rises dramatically to reveal entire 440m 24-rib onion basalt fortress, needle towers inside, and glowing hexagonal top lantern.",
        "key_events": [
            {"frame": 997, "local_frame": 37, "rel_s": 1.50, "event": "Heroes clear smoke; warm gold sunlight returns and Dawnedge resumes charging (0.57)"},
            {"frame": 1020, "local_frame": 60, "rel_s": 2.458, "event": "Crane rises revealing full 440m 24-rib onion dome fortress and hexagonal summit lantern"}
        ],
        "prompt_en": (
            "Wide-angle camera walking beside four heroes as they step out of drifting smoke past scattered rubble onto a "
            "vast hexagonal-paved plaza, then craning up to reveal the full colossal fortress: a 180 m-radius basalt drum with a "
            "violet-lit hexagonal gate, 24 enormous curving stone ribs forming an onion-shaped cage, thin needle towers inside, and "
            "a hexagonal lantern cage 440 m up. The sun breaks through again, warm gold light, the sword in the swordswoman's hand "
            "glows faintly gold from its tip."
        ),
    },
    {
        "shot_id": "S09", "title_en": "Demon King", "title_ko": "마왕", "act": "Act IV",
        "start_frame": 1057, "end_frame": 1200,
        "solar": {"m_start": 4.2, "m_end": 4.1, "altitude_deg": 2.29, "kelvin": 2328},
        "dawnedge_charge": {"start": 0.62, "end": 0.65, "allow_white_gold": False},
        "camera": {"pos": [-23, -7, 1.8], "target": [50.1, 25.5, 3], "lens_mm": 35, "motion": "over-the-shoulder behind heroes, subtle 0.5m dolly-in from local frame 60", "motion_blur": False},
        "style_refs": [REFS["heroes"], REFS["seluan"], REFS["fortress"]],
        "persistent_scars_visible": ["golem_g1_rubble"],
        "visual_blocking_notes": "Over-the-shoulders behind all 4 heroes in clear rear-3/4 view (left-to-right: Siel with tall vertical ring lens, Ine, Ria in cream/gold + crimson left half-cape, Gorvan in teal/bronze box-helm + tower shield). Ahead right: massive basalt drum wall & hexagonal gate. Gate violet fire sucks inward (f1069-1093) turning plaza pure warm amber gold; violet flame ribbon crosses bridge and condenses ground-up into 7.2m Seluan (f1153-1189); gate reignites violet.",
        "key_events": [
            {"frame": 1069, "local_frame": 13, "rel_s": 0.50, "event": "Gate violet flame sucks inward (f1069-1093); plaza shifts to pure golden sunlight"},
            {"frame": 1081, "local_frame": 25, "rel_s": 1.00, "event": "Rolling 3-5m ribbon of violet fire crosses stone bridge (f1081-1153), swinging all shadows"},
            {"frame": 1153, "local_frame": 97, "rel_s": 4.00, "event": "7.2m Seluan condenses ground-up at (55,0) with bright violet-white edge (f1153-1189)"},
            {"frame": 1177, "local_frame": 121, "rel_s": 5.00, "event": "Western gate violet flame reignites behind Seluan (f1177-1201)"}
        ],
        "prompt_en": (
            "Over the shoulders of four heroes standing on a sunlit hexagonal plaza, facing a giant fortress gate 160 m "
            "away. The violet flame filling the gate is sucked inward and the gate goes dark; a rolling ribbon of violet fire pours "
            "out across a stone bridge toward the plaza, shadows swinging as it moves; where it stops, a 7.2 m figure condenses from "
            "the ground up with a glowing violet-white edge: long legs under a split bell-shaped cloak of slate scales, a high "
            "collar of six outward-curving iron ribs, a hexagonal iron cage for a head with violet fire inside, a 9 m twisted staff "
            "with a small lantern censer hanging from it. The gate flame reignites behind him."
        ),
    },
    {
        "shot_id": "S10", "title_en": "The Fingers", "title_ko": "손가락", "act": "Act IV",
        "start_frame": 1201, "end_frame": 1320,
        "solar": {"m_start": 3.2, "m_end": 3.12, "altitude_deg": 2.04, "kelvin": 2273},
        "dawnedge_charge": {"start": 0.67, "end": 0.69, "allow_white_gold": False},
        "camera": {"pos": [40, 0, 165], "target": [40, 0, 0], "lens_mm": 50, "motion": "perfectly locked vertical top-down overhead (covers X -19..99, Y +-25m)", "motion_blur": False},
        "style_refs": [REFS["seluan"], REFS["heroes"]],
        "persistent_scars_visible": [],
        "visual_blocking_notes": "ICONIC GRAPHIC TOP-DOWN SHOT: Pale violet-lit hexagonal plaza top/bottom; horizontal warm golden sunlight band (#F2B35B) running left-to-right to dark slate bell silhouette of Seluan on right; inside the gold band, 4 razor-thin pitch-black shadow fingers creep forward (gap shrinks 11.2m -> 5.7m, NEVER touching yet!); east of Seluan, straight violet firelit band runs over stone bridge into darkness.",
        "key_events": [
            {"frame": 1201, "local_frame": 1, "rel_s": 0.0, "event": "Heroes walk slowly east (1 m/s); shadow finger gap 11.2m from Seluan's cloak hem"},
            {"frame": 1320, "local_frame": 120, "rel_s": 4.958, "event": "Shadow finger gap narrows to 5.7m; zero contact yet"}
        ],
        "prompt_en": (
            "Perfectly top-down graphic view of a pale hexagonal-paved plaza: a long glowing gold band of sunlight runs from "
            "the left edge to a dark bell-shaped giant on the right; inside the gold band four thin pitch-black shadow fingers "
            "stretch from four tiny figures at the left toward the giant's feet and slowly creep forward; east of the giant a "
            "violet band of firelit ground runs over a stone bridge into darkness. Static camera, minimal, graphic, two-colour light."
        ),
    },
    {
        "shot_id": "S11", "title_en": "Stillness & Contact", "title_ko": "정적과 접촉", "act": "Act IV",
        "start_frame": 1321, "end_frame": 1512,
        "solar": {"m_start": 2.49, "m_end": 2.3574, "altitude_deg": 1.8244, "kelvin": 2230},
        "dawnedge_charge": {"start": 0.70, "end": 0.71, "allow_white_gold": False},
        "camera": {"pos": [27, -44, 35], "target": [27, 0, 2], "lens_mm": 28, "motion": "completely locked high south side view (37 deg down), heroes left, Seluan right", "motion_blur": False},
        "style_refs": [REFS["seluan"], REFS["heroes"]],
        "persistent_scars_visible": [],
        "visual_blocking_notes": "8 seconds of tense monumental stillness! Heroes far left, 7.2m Seluan far right with bell cloak, 6-rib collar, violet flame-cage head, 9m staff & swinging pendulum censer. Wide horizontal gold sunlight band across center with 4 pitch-black shadow fingers creeping 0.96m right; Siel slowly raises ring lens; violet ward flickers every 1.74s then stays OFF before contact; ON EXACT FINAL FRAME f1512 Ria's shadow fingertip touches Seluan's cloak hem!",
        "key_events": [
            {"frame": 1344, "local_frame": 24, "rel_s": 0.958, "event": "Violet ward arc flickers (also f1386, f1427, f1469; OFF during f1498-1516)"},
            {"frame": 1440, "local_frame": 120, "rel_s": 4.958, "event": "Siel slowly lifts 2.2m ring lens"},
            {"frame": 1512, "local_frame": 192, "rel_s": 7.958, "event": "CRITICAL BEAT: Ria's shadow fingertip touches Seluan's cloak hem (X=54.0, e=1.8244 deg)"}
        ],
        "prompt_en": (
            "High side view of a vast plaza at the last minutes of sunset: on the left four small heroes, on the right a "
            "7.2 m bell-shaped giant with a caged violet flame for a head; between them a gold band of sunlight with four black "
            "shadow fingers almost touching the giant's cloak hem. Utter stillness; three violet flames (gate, tower top, the "
            "giant's head) breathe together; a violet arc ward flickers in front of the giant every couple of seconds; the robed "
            "figure slowly raises a large ring lens. In the final frame the longest black shadow tip touches the hem."
        ),
    },
    {
        "shot_id": "S12", "title_en": "Reaction", "title_ko": "반응", "act": "Act IV",
        "start_frame": 1513, "end_frame": 1608,
        "solar": {"m_start": 2.35, "m_end": 2.28, "altitude_deg": 1.81, "kelvin": 2225},
        "dawnedge_charge": {"start": 0.71, "end": 0.72, "allow_white_gold": False},
        "camera": {"pos": [90, 8, 22], "target": [17.6, 1.6, 0], "lens_mm": 24, "motion": "high reverse angle behind Seluan, slow 1m push-in", "motion_blur": False},
        "style_refs": [REFS["seluan"], REFS["golem_faded"]],
        "persistent_scars_visible": ["scorched_corridor", "golem_g1_rubble", "grey_drain_starts"],
        "visual_blocking_notes": "High reverse angle looking over Seluan's slate-scaled shoulders, 6 outward-curving collar ribs, and glowing violet-white hexagonal cage head (bottom center) west down the gold band & black shadow fingers toward the 4 tiny heroes, distant black scorched corridor, and amber horizon where distant golems & horde freeze and turn toward the plaza. Violet pulse races back along shadows hitting Ria at f1544 (red half-cape flashes grey); Seluan raises right arm slowly f1537-1573.",
        "key_events": [
            {"frame": 1513, "local_frame": 1, "rel_s": 0.0, "event": "Violet pulse launches back along black shadow fingers at 40 m/s; grey drain begins at cloak hem"},
            {"frame": 1537, "local_frame": 25, "rel_s": 1.00, "event": "Seluan slowly raises right arm (~100 deg, f1537-1573) launching 200 m/s halt wave"},
            {"frame": 1544, "local_frame": 32, "rel_s": 1.292, "event": "Violet pulse hits Ria; crimson half-cape flashes desaturated grey (f1544-1556)"},
            {"frame": 1585, "local_frame": 73, "rel_s": 3.00, "event": "Distant Faded horde and golems freeze and turn toward plaza (Compact freezes f1597)"}
        ],
        "prompt_en": (
            "High reverse angle from behind and above the giant's caged head and slate-scaled shoulders, looking down the "
            "plaza toward four tiny heroes: a violet pulse races back along the black shadow fingers toward them; the swordswoman's "
            "red half-cape flashes grey; the giant slowly raises his right arm; far away on the darkening battlefield, golems and the "
            "horde freeze and turn toward the plaza. A scorched corridor and rubble fields in the distance."
        ),
    },
    {
        "shot_id": "S13", "title_en": "Half-Sunk Sun", "title_ko": "반쯤 잠긴 해", "act": "Act IV",
        "start_frame": 1609, "end_frame": 1728,
        "solar": {"m_start": 1.10, "m_end": 1.02, "altitude_deg": 1.51, "kelvin": 2158, "visible_disc_pct": [52, 47]},
        "dawnedge_charge": {"start": 0.72, "end": 0.76, "allow_white_gold": False},
        "camera": {"pos": [40, -1.2, 0.2], "target": [0, -1.2, 1.0], "lens_mm": 180, "motion": "locked ground-level 180mm f/2.8 telephoto (focus 40m)", "motion_blur": False},
        "style_refs": [REFS["heroes"]],
        "persistent_scars_visible": ["grey_drain_creeping"],
        "visual_blocking_notes": "Pure black silhouettes of the 4 heroes against deep amber-orange sunset horizon! Left-to-right: Gorvan + huge dark vertical tower shield, HUGE HALF-SUNK ORANGE SUN DISC sitting at chest height exactly between Gorvan's shield and Ria's raised golden Dawnedge (72-76% gold, hilt still grey, NO pure white-gold yet!), Siel holding tall angled lens staff, Ine with bow. Along foreground floor, pale desaturated grey drain strip creeps right-to-left toward Ria.",
        "key_events": [
            {"frame": 1609, "local_frame": 1, "rel_s": 0.0, "event": "Sun 52% visible on dark ridge; Dawnedge glowing gold along 72% of blade"},
            {"frame": 1728, "local_frame": 120, "rel_s": 4.958, "event": "Sun sinks to 47% visible; grey drain strip creeps closer (X 25.4 -> 23.5)"}
        ],
        "prompt_en": (
            "Ground-level 180 mm telephoto, shallow depth of field: four pure black silhouettes of armoured heroes stand "
            "against a huge half-sunk orange sun resting on a dark distant ridge; the sun sits exactly between a tall tower shield "
            "and the swordswoman's raised sword, at chest height; the sword glows gold along most of its blade; heat shimmer on the "
            "horizon, a band of frozen distant armies; along the bottom of frame a grey strip of colourless stone creeps toward "
            "them. Static, silent, majestic."
        ),
    },
    {
        "shot_id": "S14", "title_en": "The Relay", "title_ko": "릴레이", "act": "Act V",
        "start_frame": 1729, "end_frame": 1872,
        "solar": {"m_start": 0.70, "m_end": 0.60, "altitude_deg": 1.41, "kelvin": 2138, "visible_disc_pct": [28.8, 23.3]},
        "dawnedge_charge": {"start": 0.76, "end": 1.00, "allow_white_gold": True},
        "camera": {"pos": [1.6, -20, 1.6], "target": [1.6, 0, 2.05], "lens_mm": 50, "motion": "locked medium-wide side view, exposure -0.8 EV", "motion_blur": False},
        "style_refs": [REFS["heroes"]],
        "persistent_scars_visible": ["ground_scorch_line_created_f1745"],
        "visual_blocking_notes": "Deep indigo-violet dusk side view! Left-to-right: Ine standing left, Ria raising Dawnedge upward, Siel holding huge tilted 2.2m circular glass ring lens, Gorvan kneeling right planting convex bronze tower shield into plaza stone! Last thin shaft of western golden sunlight reflects off Gorvan's shield up through Siel's lens into a searing focal point scorching the stone (f1745-1769), climbing the blade (f1769-1817), and at f1817 Dawnedge blooms PURE WHITE-GOLD (#FFF3D6) for the FIRST time in the film!",
        "key_events": [
            {"frame": 1729, "local_frame": 1, "rel_s": 0.0, "event": "Gorvan plants bronze tower shield into stone (26 deg incidence)"},
            {"frame": 1745, "local_frame": 17, "rel_s": 0.667, "event": "Focused beam scorches permanent black line across plaza stone (f1745-1769)"},
            {"frame": 1769, "local_frame": 41, "rel_s": 1.667, "event": "Siel smoothly steers burning focus onto Dawnedge tip; charge rockets 0.76 -> 1.00"},
            {"frame": 1817, "local_frame": 89, "rel_s": 3.667, "event": "CRITICAL BEAT: Dawnedge reaches 100% and blooms PURE WHITE-GOLD (#FFF3D6) over 4 frames"}
        ],
        "prompt_en": (
            "Medium-wide side view at dusk on a violet-lit plaza: a kneeling knight plants a convex bronze mirror shield in "
            "the ground; a thin shaft of the last sunlight hits it and reflects into a large glass ring lens held up on a staff by a "
            "robed figure; the lens focuses the light into a burning point that scorches a line across the stone, then climbs along "
            "the raised sword's blade to its tip; the sword fills with gold from tip to hilt and finally blooms pure white-gold. "
            "Deep indigo shadows, the only highlights are the beam and the blade."
        ),
    },
    {
        "shot_id": "S15", "title_en": "Decision", "title_ko": "결단", "act": "Act V",
        "start_frame": 1873, "end_frame": 1968,
        "solar": {"m_start": 0.033, "m_end": 0.0, "altitude_deg": 1.24, "kelvin": 2100},
        "dawnedge_charge": {"start": 1.00, "end": 1.00, "allow_white_gold": True},
        "camera": {"pos": [20, -18, 0.6], "target": [35, 0, 3], "lens_mm": 24, "motion": "low wide angle panning smoothly from (35,0,3) to (55,0,4) by f1921", "motion_blur": True},
        "style_refs": [REFS["seluan"], REFS["heroes"], REFS["fortress"]],
        "persistent_scars_visible": ["golden_sun_step_footprints", "grey_drain_reaches_ria_origin"],
        "visual_blocking_notes": "Low wide angle in deep indigo-violet twilight across hexagonal plaza toward 7.2m Seluan (center-left) standing before colossal violet-lit hexagonal gate (right). Ine's arrow cuts censer chain (f1895) shattering violet ward (f1915); Ria streaks across plaza at 50 m/s leaving golden footprints + 3 golden afterimages; at f1921 (SUNSET m=0) pure white-gold Dawnedge clashes with Seluan's staff creating gold-vs-violet arc, blinding #FFF3D6 white flash (+4 EV f1921-1926), expanding dust ring, guttering flames, then fade to pure black f1933-1968.",
        "key_events": [
            {"frame": 1873, "local_frame": 1, "rel_s": 0.0, "event": "Ine looses arrow across plaza (54m, 60 m/s)"},
            {"frame": 1895, "local_frame": 23, "rel_s": 0.917, "event": "Arrow snaps censer chain; Ria launches 50 m/s sun-step dash with golden footprints & 3 afterimages"},
            {"frame": 1915, "local_frame": 43, "rel_s": 1.750, "event": "Censer hits plaza shattering violet ward"},
            {"frame": 1921, "local_frame": 49, "rel_s": 2.000, "event": "CRITICAL BEAT: Dawnedge strikes Seluan's staff at EXACT sunset (m=0); +4 EV #FFF3D6 whiteout flash (f1921-1926)"},
            {"frame": 1933, "local_frame": 61, "rel_s": 2.500, "event": "Fade to pure #000000 black (f1933-1957, black through f1968)"}
        ],
        "prompt_en": (
            "Low wide angle beside a giant fortress gate at the moment of sunset: an arrow cuts the chain of a hanging "
            "lantern censer, which drops and shatters a violet ward; a swordswoman dashes across the plaza at impossible speed, "
            "leaving golden footprints and three fading golden afterimages, and strikes the giant's lowered staff with a white-gold "
            "sword: a gold-versus-violet arc, a blinding white flash, a ring of dust blasting outward, the violet flames guttering. "
            "Fade to black."
        ),
    },
    {
        "shot_id": "S16", "title_en": "4.6 Minutes Later", "title_ko": "4.6분 뒤", "act": "Act V",
        "start_frame": 1969, "end_frame": 2112,
        "solar": {"m_start": -4.6, "m_end": -4.7, "altitude_deg": 0.08, "kelvin": 2100},
        "dawnedge_charge": {"start": 0.0, "end": 0.0, "allow_white_gold": True},
        "camera": {"pos": [-2300, -300, 25], "target": [395, 0, 200], "lens_mm": 80, "motion": "locked distant telephoto, exposure +1 EV", "motion_blur": False},
        "style_refs": [REFS["fortress"]],
        "persistent_scars_visible": ["scorched_corridor", "frozen_armies"],
        "visual_blocking_notes": "Fade-in from pure black (f1969-1981). Distant telephoto centered on colossal 440m 24-rib onion basalt fortress in deep blue-violet post-sunset twilight; plain dark with both armies frozen facing the threshold; crisp horizontal sunlight shadow line at z=258m leaves lower fortress in deep indigo shadow while upper dome crown & summit lantern still catch pale last gold. At f1993 a glowing golden crack races upward from the gate (120 m/s), flares 3x brighter crossing z=258m (f2041), reaches summit lantern cage (f2065) making the violet flame thrash violently; fade to pure black f2101-2112 BEFORE showing whether the flame dies.",
        "key_events": [
            {"frame": 1969, "local_frame": 1, "rel_s": 0.0, "event": "Fade-in from black (f1969-1981)"},
            {"frame": 1993, "local_frame": 25, "rel_s": 1.00, "event": "Bright golden crack races upward from hexagonal gate at 120 m/s"},
            {"frame": 2041, "local_frame": 73, "rel_s": 3.00, "event": "Crack crosses z=258m sunlight boundary and flares 3x brighter"},
            {"frame": 2065, "local_frame": 97, "rel_s": 4.00, "event": "Crack hits hexagonal lantern cage (z=380m); violet flame thrashes violently"},
            {"frame": 2101, "local_frame": 133, "rel_s": 5.50, "event": "Fade to pure #000000 black (f2101-2112); outcome left ambiguous"}
        ],
        "prompt_en": (
            "Distant telephoto of the colossal onion-shaped stone-rib cage fortress in deep blue twilight after sunset; the "
            "plain is dark, two vast armies stand frozen facing it; only the top of the cage still catches the last sunlight in pale "
            "gold above a sharp boundary. From the gate at the base, a bright golden crack races upward through the stones, flares "
            "brighter as it crosses into the sunlit band, reaches the hexagonal lantern cage at the top, and the violet flame inside "
            "thrashes violently. Fade to black before we learn whether it went out."
        ),
    },
]

manifest_shots = []
for s in SHOTS_DATA:
    sid = s["shot_id"]
    count = s["end_frame"] - s["start_frame"] + 1
    mid_f = s["start_frame"] + (count - 1) // 2
    manifest_shots.append({
        "shot_id": sid,
        "title_en": s["title_en"],
        "title_ko": s["title_ko"],
        "act": s["act"],
        "start_frame_1idx": s["start_frame"],
        "end_frame_1idx": s["end_frame"],
        "mid_frame_1idx": mid_f,
        "frame_count": count,
        "duration_s": round(count / 24.0, 4),
        "start_s": round((s["start_frame"] - 1) / 24.0, 4),
        "end_s": round(s["end_frame"] / 24.0, 4),
        "source_clip_path": str(SLICE_DIR / "clips" / f"{sid}.mp4"),
        "first_frame_path": str(SLICE_DIR / "frames" / f"{sid}_first.png"),
        "mid_frame_path": str(SLICE_DIR / "frames" / f"{sid}_mid.png"),
        "last_frame_path": str(SLICE_DIR / "frames" / f"{sid}_last.png"),
        "recommended_style_refs": s["style_refs"],
        "camera": s["camera"],
        "solar": s["solar"],
        "dawnedge_charge": s["dawnedge_charge"],
        "persistent_scars_visible": s["persistent_scars_visible"],
        "visual_blocking_notes": s["visual_blocking_notes"],
        "key_events": s["key_events"],
        "prompt_en": s["prompt_en"],
        "negative_prompt": NEGATIVE,
    })

manifest = {
    "title": "The Last Light (마지막 볕)",
    "total_shots": len(manifest_shots),
    "total_frames": sum(x["frame_count"] for x in manifest_shots),
    "total_duration_s": round(sum(x["duration_s"] for x in manifest_shots), 4),
    "fps": 24,
    "resolution": [1920, 1080],
    "active_crop_rect": {"x": 0, "y": 138, "width": 1920, "height": 804},
    "global_live_action_style_block": LIVE_STYLE,
    "global_negative_prompt": NEGATIVE,
    "style_lock_refs": REFS,
    "shots": manifest_shots,
}

assert manifest["total_shots"] == 16
assert manifest["total_frames"] == 2112
assert abs(manifest["total_duration_s"] - 88.0) < 1e-6

OUT_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"[Manifest] Wrote {OUT_PATH} ({manifest['total_shots']} shots, {manifest['total_frames']} frames, {manifest['total_duration_s']}s)")
