# Headless low-poly tree builder: skeleton -> tube bark -> leaf cards -> UVs -> crown normals -> FBX.
#   blender -b --factory-startup -P tree_family_build.py -- <Species> --tex <dir> --out <dir>
#           [--blend <dir>] [--lod1 [--lods]] [--qa <png>] [--config <species.py>]
# <Species> is a key of CFG below (or of a dict CFG in --config). Textures are read from --tex:
#   <tex>_Bark_Albedo.png, <tex>_Bark_Normal.png, <tex>_Leaves_RGBA.png (+ <tex>_Leaves_Cards.json for
#   crown mode "sprig", written by branch_atlas.py). Writes <out>/<Species>_Tree.fbx (mesh <Species>_Tree)
#   and <blend>/<Species>_Tree.blend. --lod1 also builds <Species>_Tree_LOD1 (only for very large worlds).
# Skeleton noise is deterministic: same Species + seed rebuilds the identical mesh.
# Optional CFG keys (all off by default; see SKILL.md "Big trees"):
#   clear=[dict(poly=[(x,y)...], z=(z0,z1), margin=m) | dict(seg=((x,y,z),(x,y,z)), r=m)]  keep-out volumes
#       (deck prisms, walkway capsules): branches stop clear_pad m (default 0) before entering one, cards are
#       rerouted, then shrunk, then skipped (a skipped tip card shows as tips_uncovered); a placed card's real surface
#       (5 x 5 samples) is checked last and the card dropped if any of it reaches into a volume (not screen cards:
#       a screen is placed on purpose, e.g. beside a never-walked bridge it must hide)
#   buttress=dict(n, z=(lo,hi), reach=(lo,hi), r)   flaring roots from the lower trunk down to z=0
#       opt-in tip=<k> (end radius as a share of r, default 0.25) and dive=<m> (the root ends sink m under z=0 by t^3): thick, ground-hugging roots whose ends
#       leave the floor like a root, not a blade lying on it (L5 OldTree). Off = identical builds (the new code only runs when a key is set).
#   knees=dict(n=(6, 14), r=(1.2, 4.0), h=(0.15, 0.6), r0=(0.06, 0.15), sides=4, lean=0.15)   (opt-in, K-K: swamp
#       cypress knees) short tapered capped bark cones standing on the ground around the trunk: n knees at r m from the
#       trunk axis (uniform in area), h m tall, base radius r0, leaning up to `lean`; each is a ground-rooted 3-ring
#       depth-0 tube from 0.08 m below ground (no flare, no flute, `sides` sides; ~20 tris each), so it counts as rooted
#       bark and carries no cards. Own random sequence (seed-based) appended last: every other branch and card is
#       unchanged. Off = identical builds.
#   flare=dict(r=1.3, h=0.35, skirt=0.05, steps=2)   root flare: ground-rooted stems widen to r x at z=0 over h m
#                                    (<= 30 % of the stem; `steps` rings), plus a closed skirt ring `skirt` m below ground
#       opt-in skirt_axis=s: the skirt runs on along the stem's first segment instead of straight down (no kink at
#       the ground on leaning stems when the base is seen without terrain); s = the pack scale the mesh ships at
#       (horizontal offset / s, because the pack scales x/y but keeps underground depths). Off = identical builds.
#   side=[dict(n, z=(lo,hi), len, ang, r, tip, gnarl, up)]  extra trunk limbs/stubs at given heights (no children)
#   props=dict(n, z=(lo, hi), out=(lo, hi), r=0.35, tip=0.75, curve=0.25, segs=5, gnarl=0.0, sink=0.06) (opt-in, K3)
#       stilt / prop roots: n tubes, evenly around (own random sequence), each from a trunk point at arc share z
#       (base buried inside the trunk) arching out and down to the ground `out` m from the trunk axis, `sink` m under
#       it; radius r x the trunk radius there -> x tip at the ground; bowed up by curve x length. No cards, no taper,
#       no merge, never a crown head or sprig card (terminal_ends / sprig_crown skip them). Off = identical builds.
#       props may be a list of such dicts (one random sequence each). src="limbs" (pillar roots, banyan): n tubes from
#       points at arc share at=(lo, hi) on depth-`depth` (1) limbs spread round the crown, straight down (curve 0) to
#       the ground drift=(lo, hi) m further out, r (0.6) x the limb radius there -> x tip (1.2, thicker at the ground);
#       points below minz (1.5 m) are skipped. Built after the levels; avoid `smooth` (it would move the limbs).
#       Limb-pillar extras (opt-in; any of them switches the entry to the extended build): rv=(lo, hi) radius x range;
#       lean=(lo, hi) deg (foot moved in a random azimuth); fuse=(p2, p3) chance of a fused pair / triple (members
#       side by side along the limb gap (0.9) x its radius apart, splayed fuse_spread (1.8) x their radius at the
#       foot, 0.5-0.85 x as thick); collar=dict(r, h): top on the limb axis, swelling to r x the limb radius (<= 0.62)
#       inside it and easing to the pillar radius h m under the limb (no butt joint; the pillar tapers up to <= 0.5 x
#       the limb radius); collar flare=<w> (opt-in, with flare_at=<a>, default 0.7): a flared union instead: the top
#       ring on the limb axis widens to w x the limb radius at a x it under the axis (the limb skin wraps down into
#       it), then the concave ease to the pillar over h m with one more ring; the packed LOD1 keeps every collar ring.
#       foot=dict(r, h): ground ring x r, easing in over h m; hang=(lo, hi): an aerial root
#       hanging that far and ending in the air (>= floor (1.2) m up; tip < 1 thins it); sides: tube sides.
#       deep=<m> (opt-in, pillars): a straight full-girth shaft that far on below the flared ground ring, so a pillar
#       stays in the soil when the tree is planted on a slope (else its buried end cone shows as a spike over the
#       grass downhill); a pack step that scales x/y but keeps underground depths ships it unscaled (2.5 m built =
#       2.5 m shipped, not x0.7). hard=True (opt-in, hang): the floor also holds after the avoid slide / late re-seat (a
#       curtain moved down is squeezed toward its top); check with `bark_clash_check.py --tips` (FLOAT 0.1-2.2 m
#       shipped, pillar burial). Off = identical builds.
#   levels[i] wave=dict(amp, n, side) (opt-in): sinuous limbs: each step tilted up/down by amp x sin over n cycles
#       along the limb (+ side x a sideways sway), own phases per limb; the heading itself drifts as before. lead=<f>
#       (opt-in): the wave fades in over that fraction of the limb (0 at the parent), so the limb leaves at its drawn
#       angle (Banyan v3: a first step the wave pitched level ran across the trunk top as a band). Off = identical.
#   levels[i] sides=(lod0, lod1) (opt-in): tube sides of that level's limbs (and their merged continuations).
#   levels[i] collar cmax=<c> (opt-in key of the collar dict): the base ring is at most c x the host's radius at the attach point (never under the
#       limb's own radius), so a limb on a host thinner than its collar (the top whorl on a 2 cm leader) gets no collar that overlaps its neighbours.
#   levels[i] root_clear=<k> (opt-in, not with root_out): a limb thicker than its host (parent radius < the limb's base radius) is shifted rigidly
#       k x its own base radius out along its radial (cards and children follow): the top whorl's bases leave the thin leader instead of crossing.
#   fork stride=<n> (opt-in): the fork limbs keep every n-th ring in the packed LOD1 (1 = every ring: round fork elbows).
#   levels[i] collar=dict(k=1.7, h=1.5) (or a number = k; fork collar too; opt-in, mesh only): the limb's base ring (inside its
#       parent, on the parent's axis) is k x wider and ONE plain ring is added h x the limb radius past where the limb leaves the
#       parent tube, so the limb swells over its first 0.2-0.4 m into a branch collar instead of a constant tube butted on
#       the stem (the 'pipes' of the Sea almond review, 2026-11-04). +1 ring per limb. The base cone apex follows (`bury` x
#       the wider radius; keep `bury` small), base_clamp pulls anything that leaves the parent back in. Off = identical.
#   levels[i] stride=<n> (opt-in): the packed LOD1 (lod1_subset) keeps every n-th ring of that level's limbs and of the
#       chains merged into them (default 2). 3 on short leafy shoots drops one ring of three, which pays for the sides of the
#       limbs above them. Off = identical builds.
#   blunt=dict(r=(r1, r2, ...), cap=0.6) (opt-in, taper trees): the end radius of every tapered branch end, by the depth of the
#       chain's last member (index depth-1, the last entry holds for deeper), instead of the 3 mm needle (TIP_R); never wider
#       than the branch's own end radius before the taper. cap: the end cone's height as a share of the end radius (default
#       2.5 x, min 2 cm: a spear); 0.6 = a low dome. Twigs that end inside a leaf cluster as a blunt stub, not a spike that
#       shows edge-on as a dark line past it. Same tris. Off = identical builds.
#   levels[i] keep_rings=True (opt-in): the packed LOD1 meshes every ring of that level's limbs (and their merged
#       continuations) instead of every other one, so sinuous limbs keep round elbows (more bark tris).
#   flute=dict(n, amt, base, base_h, twist, vary) (opt-in, use sides[0] = 2 n): depth-0 stems fluted like fused root
#       strands: ring vertices alternate ridge (+amt, each strand x 1 +- vary) / groove (-amt), ridges deeper by
#       base x toward the ground over base_h m (buttresses), the ring turned twist rad per m up (spiralling strands).
#       On a far level (--lods) whose stem has fewer sides than the tree's own, every ring vertex takes one radius, that
#       of a regular polygon as wide on average as the outline of LOD0's ridges: with 4 sides the ridge / groove
#       alternation leaves 2 ridges and 2 grooves, a fin that is a thin stick seen edge-on, and with 3 sides the flare
#       stands on one side only (SwampCypress LOD1 at 69 m, SwampCypressGrand LOD1 / LOD2; model gate 2026-12-22).
#       far="alternate" keeps the alternation there (never wanted so far).
#   crown fill_under=dict(frac, size, mindepth, minz, out, down) (sprig, opt-in): frac x count of the cards (within
#       count, like fill) go on the inner limbs pointing out and down, so the crown reads as a leaf mass from under it.
#   crown (rosette) dead start=<m>, tilt_z=True (opt-in): dead fronds hang from `start` m under the head top (not
#       below the live zone) down over `zone` m; with tilt_z the top ones take tilt hi (splayed out) and the lowest
#       tilt lo (hanging): a petticoat that flares toward the head and tapers down (WashingtoniaSkirt). No draws.
#   crown (rosette) dead max=k (opt-in): at most k dead fronds per plant over all heads (the first heads take them):
#       clumps whose dead-leaf exemption is per plant, not per head (Banana: 1 per plant).
#   crown (rosette) unsqueeze=k (opt-in): each frond's width aspect = k / its cell's Cards.json `squeeze` (x young / dead
#       `width`) instead of one crown `aspect`: atlases whose cells were fitted with very different squeezes (Cordyline
#       tufts 0.12-0.26) each build at k x their drawn width.
#   crown (rosette) az_jit=<deg> (opt-in): each frond turned up to this far off its place on the golden spiral (uneven gaps).
#   crown (rosette) az_world=<deg> (opt-in): every head's first frond leaves at this azimuth from world +X (deg, CCW) instead of a random
#       one; with spread=0 all its fronds share it (flat cards that must face one way: wall streaks, ledge blankets, curtains). Off = identical.
#   crown (rosette) min_fronds=<n> (opt-in, default 3): fewest live fronds per head (1 = a single flat card: wall streaks, blankets).
#   crown (rosette) az_out=<deg> (opt-in): every head's first frond leaves along the head stem's horizontal heading away
#       from its base (stem base -> head), +- az_out deg derived from the per-head az0 draw (no extra draws): one leaf per
#       petiole that faces outward, as on aroids (Monstera, ElephantEar); a vertical stem falls back to the random az0.
#   crown (rosette) below=True (opt-in): heart-shaped blades whose Cards.json attach is the sinus, not the cell bottom:
#       one extra row is meshed BEHIND the attach along -(first segment direction) in the blade plane, length
#       L x av / (1 - av), UV v from the cell bottom to the attach, so the basal lobes sit past the petiole tip
#       instead of being cut off. The card's attach (attach_report, snap) is the top of that first quad. +1 row per frond.
#   crown (rosette) young rank=(lo, hi) (opt-in; needs cell_rank or age_rank): young fronds only on the heads whose
#       stem-length rank (0 = longest stem, 1 = shortest) lies in lo..hi; replace=True: those heads carry only the young
#       frond(s), no live one (ElephantEar: one rolled young leaf on the shortest petiole).
#   crown (rosette) mid_floor=<m> (opt-in, default 0.1): the lowest a frond's midrib may reach (droop relaxed above it,
#       else the frond is dropped): ground rosettes whose fronds leave the stem a few cm up (BirdsNestFern 0.02).
#   stem_tip=dict(r=k, cap=m) (opt-in, depth-0 stems): the stem's end ring is k x its radius and the end cap is a cone
#       m high (instead of max(r, 2 cm) on a rosette): petioles that end under a blade, not a spike past it.
#   crown (rosette) cell_rank=[(frac, [cell, ...]), ...] (opt-in): live fronds take their atlas cell by their head's
#       stem-length rank (longest first; the bands' fracs share the heads in order) instead of at random, the cell in
#       the band chosen by the same draw (rng sequence unchanged): big adult leaves on the long petioles, juveniles on
#       the short ones. age_rank=True (opt-in): a one-frond head's age (tilt hi..lo, droop lo..hi) = its stem-length
#       rank (longest = 1: flattest and most drooping, shortest = 0: upright) instead of 0 for every head.
#   crown (rosette) clear=<m> (opt-in): every frond point (midrib and edges) stays `clear` m above the ground (droop
#       relaxed as for the 0 / 0.1 m default, else the frond is dropped): sucker leaves off the ground (Banana).
#   crown (rosette) clear_bark=<m> (opt-in): no frond surface (midrib, edges, between rows) rests within `m` m of the
#       skin of any bark tube outside its own attach zone (radius 1.5 x the stem radius at A + 0.1 m). A frond lying
#       across a neighbouring branch or cane tip carries leaf wind weights there (tremble G, raised bend A) the bark
#       lacks, so in the wind it slides out of it (TreeLODs wind pass-through base slip; Pandanus limbs, Cordyline
#       canes). A clashing frond is turned 10 / 20 / 30 deg about its stem either way, else dropped. Prints STAT.
#       clear_bark_own=False (opt-in): only the other stems' tubes count, not the frond's own (palm suckers beside a trunk).
#   crown (rosette) solid=dict(at=(0, .42, .66, .875, 1), far=(0, .42, .875, 1), w={cell: (w0, ...)}, channel=0.12, thick=0.14,
#       under=<cell>) (opt-in; agaves, aloes): thick succulent leaves instead of single cards. at = the rows (arc fractions),
#       w = the painted leaf's width at each of them (share of the cell; the widest row must be in `far` too). The upper side
#       is a trough (edges `channel` x width above the midrib); the underside (cell `under`, default the leaf's own) has a
#       keel `thick` x width under it and ends at the last row but one, where it closes onto the upper side: the painted
#       spine past it is one sheet. Both sheets carry their own painted outline on the common rim, so the cut-out edges meet.
#       Faces wound outward; rims share positions, not vertices (own normals per side). Use leaf_normals "solid".
#       Far levels take the rows of `far` (lods segs only switches the level on; grow widens). Off = identical builds.
#   crown (rosette) bud=dict(len, r, cell, w) (opt-in): a closed pointed bud of furled leaves on every stem top
#       (tree_flowers.leaf_bud): no stem end shows in the heart. Own shape, no draws.
#   crown (rosette) head_cone=<m> (opt-in): a limb that ends in a head narrows to a point over its last m metres, inside the
#       leaves, instead of a blunt log end showing in the middle of the head. Same tris. Off = identical builds.
#   crown (rosette) head_exact=True (opt-in, with head_cone; far levels only): the ring under that point and the point itself lie
#       where the shipped near level has them, also when the ring thinning made the last segment longer, and the base clamp cannot take the
#       point for a base and close it flat (it did on limbs with a narrowed base: heads floated 17-34 cm above bare stubs).
#   min_ring=<k> (opt-in; 0.75 with crown head_exact; far levels): no two rings of a tube closer than k x the radius, and none
#       behind the ring before it: the inner one is left out (a head ring set back past the thinned ring folded the tube over)
#   crown (rosette) twist_flat=True (opt-in): the drawn `twist` turns the whole frond about its spine instead of growing toward the
#       tip. One-segment fans: a twisted quad folds along its diagonal and breaks the painted blades. Off = identical builds.
#   crown dead flat=<segs> (opt-in, with solid): the dry leaves are single folded sheets of that many segments, faces up.
#   crown dead out=<k> (opt-in): rooted k x the stem radius off the axis, so steep dry leaves hang over the stem, not inside it.
#   crown dead clear=<m>, mid_floor=<m> (opt-in): the two ground limits for the dead fronds alone (a skirt that runs into the soil).
#   leaf_normals=dict(mode="heads" | "solid", up=0.6, floor=0.05) (opt-in, replaces the `proxy` normals of the leaves):
#       "heads": every rosette head shades as its own ball (Joshua tree: 20 heads far apart; one dome over the crown gives
#       the low heads down-facing normals); centre=(x, y, z) = one ball about that point instead (cane shrubs: ocotillo);
#       "solid": geometric normals of the solid leaves + an up bias. No normal's up falls below floor. See
#       tree_normals.own_leaf_normals. own=[cell, ...], own_up=0.35 (with heads): faces showing those cells (3D flowers) shade by
#       their own shape instead. Off = identical builds.
#   bloom=dict(kind="panicle" | "spike", ...) (opt-in, tree_flowers.py): the 3D flowers of a _Bloom version (agave flower stalk,
#       ocotillo spikes), built after the crown in every level, so the plant under them is the base version. Off = identical.
#   vines=dict(count, size, z=(lo,hi)[, cells=[i,...]][, shrink=True])   hanging sprig cards under depth>=1 branches
#       (epiphytes / draped foliage); cells (opt-in): the hanging cards draw only these atlas cells (strands under a
#       crown of sprays); shrink (opt-in): hosts under one card length are kept, their cards shrunk to crown `ground`
#   low_tips=dict(min=3, n=4, reach=1.0, size=0.6, ground=0.1, cut=0.3)   bare low limbs (sprig): every terminal limb
#       chain carrying fewer than `min` cards gets `n` more over its outer `reach` m (one at the tip), card length
#       `size`, kept above `ground`; chains lying entirely below `cut` m (ground limbs, never leafy) are not meshed.
#       Added after every other card with its own random sequence: no other card moves. Off = identical builds.
#       tip_t (opt-in, default 0.97): where the tip card sits on the tip member; the default leaves its last 3 % bare
#       (0.3 m on a 10 m weeping arch): 0.995 roots it at the very end. Off = identical builds.
#   crown roll_tilt=(lo, hi) (sprig, opt-in): each card is rolled about its own axis so its plane stands lo..hi deg
#       (random sign) off the plane through the axis and the horizontal; replaces `flat`'s face-to-sky roll (flat still
#       levels the direction). For low mats whose face-up cards read as flat rosettes. Own random sequence: card
#       positions and directions are those of the plain build until the ground keep-out shrinks or skips a rolled
#       card differently. Off = identical builds.
#   crown tip_upbias=<float> (sprig, opt-in; bamboo): the card on every ground-stem tip uses this upbias instead of
#       `upbias` (e.g. +0.4 under a hanging -1.8 crown), so the culm tip carries its own rising spray instead of a bare
#       whip above the crown. crown tip_upbias_all=True (opt-in): every terminal tip's card uses it (weeping mound:
#       low drooping twig ends get a level tip card that clears the ground instead of being skipped, tips_uncovered).
#       No extra random draws. Off = identical builds.
#   crown tip_t=<float> (opt-in, default 0.97): where the card on every terminal end sits along that member; 0.97
#       leaves the last 3 % bare (a long rising shoot showed 0.26 m bare tips, bare_limbs, Monkeypod 2026-10-30);
#       0.995 roots it at the very end. No extra random draws: off = identical builds.
#   hug=dict(c=(x, y, z), rad=(rx, ry, rz), at=0.92, depth=(0, 0)) (opt-in; clipped hedges / balls): branches of these
#       depths slide along the ellipsoid level surface `at` of (c, rad) instead of growing through it: once a branch
#       reaches that surface each next segment keeps only its tangential direction and its end is put back on the
#       surface, so ground canes run up and over the inside of a clipped shell and every sprig card rooted on them sits
#       just under the face (cheap leaf carriers for a dense clipped surface). No extra random draws: off = identical.
#   crown surface=dict(c=(x, y, z), rad=(rx, ry, rz), chord=1.0, max_up=None, skin=0) (sprig, opt-in; clipped topiary): each
#       card keeps its root on the twig but lies along the level surface through that root of the ellipsoid (c, rad),
#       facing out, dipped by `chord` x the angle that brings its far end back onto that surface (osculating circle, <= 40 deg);
#       max_up (deg) rolls it about its axis just enough that its face stays >= max_up off horizontal. Use without
#       roll_tilt (it would override the roll). c="root": the ellipsoid is centred on the root of each card's own twig
#       (+ lift m up), one small dome per twig cluster (cloud-pruned pads). skin=k (opt-in, < 1): the root moves k x the
#       twig radius out along that surface normal, so the card lies on the outer side of a twig running along the face
#       instead of halving it (still inside the attach tolerance). No extra random draws: off = identical builds.
#   hug / crown surface p=<k> or shape="cone" (opt-in, both dicts; Park K-C clipped hedges 2026-11-25): the shell is a
#       superellipsoid (|x/rx|^p + |y/ry|^p + |z/rz|^p; p 6-10 = a clipped box or wall: flat faces, rounded edges) or a
#       cone (c = the base centre on the ground, rad = (base rx, base ry, height)) instead of the ellipsoid (shell_rho);
#       a surface card's dip then puts its far end back on the level surface through its root (0 on a flat face, the
#       card bends down over an edge, <= 40 deg, x chord). surface rise=(lo, hi) (opt-in, deg): each card tilts lo..hi out
#       of the face (a hash of its root, no random draws), so leafy tips stand proud of the clipped face and break the
#       outline. Off (no p / shape / rise key) = identical builds.
#   crown surface clamp=<tol> (opt-in): every surface card must keep its corners within shell_rho <= 1 + tol: a card that
#       leaves the shell is first turned about the face normal at its root (45, 90, 135, 180 deg either way: over an edge
#       it lies along it instead), then shrunk (x0.8, up to 6 times), so a clipped hedge keeps its section (0.6 m cards
#       over the top edge of a 0.9 m wall stood 0.45 m out of each side) and crisp edges. No draws: off = identical builds.
#   crown surface clamp_m=<m> (opt-in, replaces clamp): the same turn-then-shrink fit, but against the shell grown by m
#       metres on every axis (rad + m), so the allowed overhang is the same in metres on the long faces and on the ends
#       (a relative clamp 0.3 let the end sprays of a 3 m hedge section stand 0.45 m past its end planes: loose end
#       tufts, Park C1-park-pass4 YHC1). No draws: off = identical builds.
#       clamp_m=(x, y, z) (opt-in): per-axis metres, e.g. a hedge section whose cane shell (rad x) reaches the half
#       pitch of a run, so the outer face sprays of butted sections meet at the joint, while its ends are still held
#       to a small overhang (Park YHC2 / PHC2 round 4). A number = unchanged.
#   crown surface inner=dict(inset=0.15, size=0.7, step=0.4, cells=[...], jitter=35, seed=8053) (opt-in; K-C clipped
#       box/ellipsoid shells): after every other card, a shell of large cards just inside the clip surface: the shell
#       (c, rad - inset; inset a number or per-axis (x, y, z) m) is gridded at about `step` m over its long faces, ends
#       and top (never the bottom), each point put radially onto its level surface, one card centred there lying in
#       the tangent plane facing out (axis up the side faces / along x on the top, turned +-jitter deg, half of them
#       flipped and U-mirrored), lifted clear of `ground`, then shrunk (x0.8, up to 4 times) until its corners stay inside the clip surface (grown by
#       clamp_m when set, like the outer cards) and above `ground`, else skipped. The open outer sprays then show leaf depth behind them, never sky (S-0128: cards, not
#       a textured hull). These cards are not rooted on a twig (no snap, unstack or attach report). Own random
#       sequence (`seed`), placed last: every other card is unchanged. Prints STAT inner. Off = identical builds.
#       inner edge=k (opt-in): a second card on every end column and along the top row of both long faces, k x step in
#       from the edge (the joints of a run and the top edge, where the fit shrinks cards most). Off = identical builds.
#       inner up=True (opt-in): the side cards are never flipped head-down, so no painted twig base stands at the top
#       edge as a pale stub over the clipped top (Park BE2 / Y-n1); the flip draw is still taken. Off = identical builds.
#       inner slide=True (opt-in): a card whose corners leave the fit shell first slides in along the shell axes
#       (corners to 0.985 / 0.96 / 0.93 / 0.9 x the fit half-axes, never up off the ground), keeping its size, and is
#       shrunk only if that fails: the end columns reach the end planes at full size, so the inner shells of
#       neighbouring sections in a run overlap at the joint (Park YHC2/PHC2). Prints `slid`. Off = identical builds.
#       inner ends=dict(inset=0.05, size=<crown size>, step=<inner step>, cells=<crown cells>) (opt-in): after the
#       inner cards (same random sequence, so they are unchanged) a layer of crown sprays on both end planes, gridded
#       at `step` on the shell (rad - inset; a number or per-axis), turned by end_yaw and fitted like the inner end
#       cards: the square ends of a hedge section whose canes all climb its long faces (so that butted sections meet
#       at the joints) stay leafy, not a panel of the dark inner cards (Park YHC2 round 4). Off = identical builds.
#       inner fit_m=<m> | (x, y, z) (opt-in): the inner cards fit against the clip surface grown by these metres
#       instead of clamp_m (e.g. x 0.2 with clamp_m 0.1: the transparent margin of an end-column card may pass the end
#       plane, so its leaves reach the outer sprays' envelope and overlap the next section's). Off = identical builds.
#   crown surface end_yaw=(lo, hi) (opt-in, deg; box shells): every surface card whose root lies on an end face (shell
#       normal |n_x| > 0.7) and every inner end card turns lo..hi deg about the vertical (sign and amount from a hash
#       of its root, no draws) before the clamp fit, so the end faces are not edge-on from the long faces: SoftCrown
#       fades edge-on cards, and at a run's joints only end cards stand in the line of sight (Park YHC2/PHC2: a
#       hairline seam at every joint in Unity). Off = identical builds.
#   crown cells=[i, ...] (sprig/bamboo, opt-in): cards draw only these cells of <tex>_Leaves_Cards.json (one atlas;
#       e.g. a subset of sprays per variant). Every leaf cell is an open spray, never a dense leaf patch (user
#       2026-10-27). Same single rng.choice per card: off = identical builds.
#   crown cell_scale=True (sprig, opt-in): each card's length x its drawn cell's Cards.json "scale" (default 1), so a
#       cell painted with bigger leaves builds the same leaf size in metres as the others (Masaki cell 1, 2026-10-27).
#       No extra random draws: off = identical builds.
#   crown roles=dict(frac=0.2, low=True) (sprig, opt-in; needs Cards.json cells with "role": "full" | "lateral" |
#       "shoot" | "sprig", optional "scale" = card length multiplier, default 1): a dry first pass on a copy of the
#       random state finds every card's far end; the cards that stick out of the crown (the `frac` share of tip and
#       main cards furthest out of the crown ellipsoid, plus every low_tips card if `low`) show a lateral/shoot/sprig
#       cell, the interior and fill cards a "full" cell (per-card own sequence). Same cards, places, directions and
#       count; a role cell that would hit `clear`/`ground` falls back to the drawn cell. Prints STAT crown roles.
#       roles group=<k> (opt-in): every card rooted on the same branch within k x the median card length of an "out"
#       card's root (the whole cluster on a protruding tip, low limb chains) turns "out" too, and the out cards of each
#       branch take the lateral/shoot/sprig cells in turn along the branch (no two neighbours alike) instead of the
#       per-card draw. Off = identical builds.
#       roles top=<k> / above=<m> (opt-in, varied cells on the rim and underside only): a card may turn "out" (seed,
#       low_tips or group member) only if its far end lies at or below zc + k x rz of the crown ellipsoid (k 0 = the
#       lower half: a flat umbrella's top keeps full cells) and its root at or above `above` m (low limbs keep full
#       cells). `frac` still counts over all tip and main cards. Off = identical builds (StonePine 2026-10-27).
#       roles bare=<m> (opt-in): a card with more than m metres of bare limb behind its root (bare_behind: back along
#       its limb chain into the parent limbs to the nearest other card root or leafy side branch; trunks not counted)
#       keeps a full cell; frac takes the next eligible card. Off = identical builds (AleppoPineLean 2026-10-27).
#   crown floor_base=True (sprig, opt-in): no card hangs below the base of its limb (where its merged chain leaves
#       its parent) towards the trunk: a card whose lowest corner is under that base and nearer the trunk axis than its
#       root is levelled (heading kept, tip not below its root) and laid face up, then shrunk (x0.75, up to 5 times) or
#       skipped until no corner is below min(base, root). No random draws, but a skipped card is redrawn (later cards
#       move). Prints STAT floor_base. Off = identical builds (StonePineYoung pendant cards by the trunk, 2026-10-27).
#   crown mirror=True (sprig, opt-in): about half the cards (per-card own sequence) show their cell U-mirrored; the
#       mirrored attach point stays on the branch axis. Off (both) = identical builds.
#   crown size_jitter=(lo, hi) (sprig, opt-in): every card's size x lo..hi on top of the drawn 0.85-1.15 (own random
#       sequence): the painted leaf spacing and size differ from card to card (SeaGrape "coin necklace" review,
#       2026-10-31). Off = identical builds.
#   crown roles rin=<r> (opt-in): a card turns out (sparse shoot/sprig cell) only when its root lies at or beyond r in the
#       crown-ellipsoid units of card_roles (0.75: roots in the inner quarter keep full cells). Off = identical builds.
#   crown unstack=dict(deg=6, mm=8, stack_deg=15, stack_off=0.1, stack_rad=0.5, stack_max=0.6, tilt=(lo, hi), rounds=2,
#       seed=0) (sprig, opt-in; JapaneseMaple fix round 2026-11-10, review jpmaple_family_1105 #2-#4, #6, #8): a roll pass on
#       the FINAL cards (after snap_cards_to_bark, so the real LOD1 geometry, sizes, mirror and snap moves count). Each
#       card may only be rolled about its own axis through its atlas attach point (the painted twig stays on the branch;
#       centre, heading, size, cell and card count never change), to a roll inside `tilt` (default: the crown roll_tilt,
#       else 10-90 deg; both signs). (1) Coincident cards: a card whose plane is within `deg` deg of another card's plane
#       (|n1.n2| >= cos deg) while their surfaces come within `mm` mm over the overlap (11x11 samples of each card against
#       the other's plane and quad) z-fights from some distance; it is re-rolled to the candidate with no such pair (nearest
#       roll first; the least-bad candidate if none is clean, STAT prints the count left). (2) Parallel stacks: a card with
#       `stack_max` m2 or more of other cards within `stack_rad` m whose plane is within `stack_deg` deg and `stack_off` m
#       (the reviewer's stack measure: a plate when large, edge-on streaks seen along it) takes the candidate roll that
#       lowers that sum most (accepted when it lowers it below 70 %), `rounds` sweeps, worst first. Deterministic (no random
#       draws). Prints STAT <name> unstack coincident N rolled N left N stack_over N rolled N p90 a -> b. Off = identical builds.
#       unstack view=dict(az=(-50, -10), radii=(3, 4, 5), eye=1.3, zr=(1.4, 2.4), deg=10, frac=0.3, other=0.25) (opt-in, inside
#       unstack; review jpmaple r2 S1): a third pass for a viewing sector. Cameras (shipped m) sit on the ring azimuths `az`
#       (atan2(y, x) deg, every 10 deg) at `radii` from the trunk axis, eye height `eye`; a card with centre in the height
#       band `zr` is edge-on from a camera when its plane lies within `deg` deg of the sight line (streaks). A card edge-on from
#       `frac` or more of the sector cameras takes the roll candidate (same candidate list, coincidence/stack rules as above)
#       with the smallest score = sector edge-on share + `other` x the share over a 12-azimuth ring (the other sides must not
#       gain a band); applied only when the score drops. STAT prints view flagged N rolled N. Off (no view key) = identical.
#   crown max_rise=<deg> (sprig, opt-in; weeping mounds): a card whose axis rises more than max_rise deg above
#       horizontal is lowered to max_rise, keeping its heading (0: every card tip-out or tip-down, the willow rule).
#       Applied after `flat`, before surface/roll_tilt. No extra random draws: off = identical builds.
#   crown max_fall=<deg> (sprig, opt-in): likewise a card whose tip falls more than max_fall deg below horizontal is
#       raised to -max_fall (55: no card within 35 deg of hanging vertical; an edge-on hanging card reads as a
#       stippled vertical stripe). Off = identical builds.
#   crown face_out=dict(c=(x, y, z), rad=(rx, ry, rz), k=0.8) (sprig, opt-in): each card is rolled about its own axis
#       so its face turns toward the outward normal of that ellipsoid at the card root (k = share of the normal vs
#       the drawn roll): a dense mound seen from outside shows card faces, not edge-on streaks (SeaGrape review
#       2026-10-30). Applied after roll_tilt. No extra random draws: off = identical builds.
#   crown hang_side=dict(side=1, jitter=20, out=True) (sprig, opt-in; side-view hanging-shoot atlases, Norway spruce /
#       larch 2026-11-08): the atlas cells are a limb segment seen from the side, the limb running from the attach point
#       up the cell (along the card axis d) and its shoots hanging off one cell side (`side` +1 = the cell's +u / right
#       edge, -1 = its left edge). Each card is rolled about d so that side faces world down (roll = UP x d), then turned
#       by +-`jitter` deg about d (own random sequence 6131), so the shoots hang toward the ground and lean toward the
#       limb tip. out=True: a card whose heading points back at the trunk (fill cards leaning inward) has its radial
#       part mirrored outward first, so no painted limb or shoot points at the trunk. Applied to every sprig card
#       (tip, main, fill, low) after face_out and overrides surface / roll_tilt / face_out rolls; U-mirror is off for
#       these cards (it would turn the hanging side up) and floor_base keeps the roll. Card direction otherwise comes
#       from tilt / upbias / max_rise / max_fall as before. No draws when unset: off = identical builds.
#   crown mound=dict(h, r, open=0.25, lobes=4, amp=0.22, holes=7, hole_size=0.45, hole_scale=0.45, tol=0.05,
#       c=(0, 0, 0), seed=6151) (sprig, opt-in; K-H chenopod mounds: saltbush, bluebush, ruby saltbush): the cards dress a
#       LOBED, HOLED half-ellipsoid dome of half-height h and radius r on the ground at c instead of a smooth ball. The
#       outline radius is r x (1 + amp x (0.6 cos(lobes az + p1) + 0.4 cos((lobes + 1) az + p2))) (`lobes` 3-6: an
#       irregular plan). Holes: a smooth field of `holes` random bumps (angular size hole_size rad) on the dome directions,
#       thresholded so that `open` of the dome (0.15-0.35) is gaps showing twigs and ground: a card whose middle lies in a
#       gap is skipped (and redrawn elsewhere by the count loops), a tip / low_tips card is kept at hole_scale x its size
#       so no twig end goes bare. Every card is then shrunk (x0.8, up to 6 times) until its corners lie within 1 + tol of
#       the lobed dome; a card still outside is skipped (tip / low cards keep the smallest size). Prostrate mats: h << r.
#       Setup draws come from its own sequence (`seed`); no per-card draws. Prints STAT mound. Off = identical builds.
#   crown fill up=0.6, minz=<crown minz>, t=(0.35, 0.97) (opt-in): the fill cards' up lean (d*0.4 + to_axis*inward +
#       UP*up; < 0 leans them down over the limbs), the lowest fill root and the arc-fraction range along each limb (a
#       wide fork's bare limb roots: BanyanGrove t 0.15). Defaults = the old fixed values: off = identical builds.
#   low_tips bare=dict(run=3.0, step=1.2, share=0.5, zmax=None) (opt-in): a low limb that carries its cards on its
#       twigs and at its tip only stands bare for metres (LondonPlaneGrand, model gate 2026-12-22: "two low limbs stay
#       bare for 4-6 m with thin tufts at the end"). On the outer `share` of every terminal limb chain, each stretch
#       longer than `run` m without a card rooted on the chain itself gets a card every `step` m (evenly spaced), built
#       like the low_tips cards (their size, ground and `out`); zmax: only roots at or below that height (the limbs
#       under the crown: above it the crown's own cards hide the limb). Placed after the low_tips cards with its own
#       random sequence (7949), the low sequence goes on as it was: no other card moves. Prints STAT low_tips bare.
#       out=(lo, hi) in it: these cards alone are re-aimed tip-out as below, and a bare end gets one more at its very tip
#       (RiverRedGumOld, 2026-12-25: hanging cards left the limb end standing out above them); size: their own card size.
#       Off = identical builds.
#   low_tips out=(lo, hi) (opt-in): each low_tips card is re-aimed tip-out: heading = radial from the trunk + its own
#       drawn heading, elevation lo..hi deg (own random sequence 7937), so no low card hangs vertically (an edge-on
#       hanging card reads as a stippled vertical stripe). Off = identical builds.
#   crown crest=dict(n=80, size=1.4, cells=[0, 1, 2], step=0.25, cell=0.6, band=0.3, zmin=0.5, space=0.55,
#       rise=(-5, 20), both=True, face_up=(20, 50), out=0.15, mindepth=1, seed=7993) (sprig, opt-in; weeping crowns):
#       every card of a hanging crown hangs below its root, so the top of each arching limb stays bare and the crown
#       reads outlined by wire (BoothAssets SakuraWeeping, JP promo thumbnail). Crest points = limb samples (every
#       `step` m on depth >= mindepth) within `band` m of the highest limb point of their `cell` m xy grid square and
#       above zmin x height; highest first, at least `space` m apart, at most n. Each gets one spray card rooted on the
#       axis, lying along the limb (either way if `both`, `rise` deg above horizontal, + `out` x the radial) in the
#       limb's vertical plane tilted `face_up` deg to face out and up, so its blossom covers the crest from the side and
#       from above without standing up out of the dome. Placed last with their own random sequence: every other card
#       is unchanged. Off = identical builds.
#       follow=True: the spray is first turned outward (away from the trunk), and `rise` (use <= 0) is measured from the
#       limb tangent's own slope clamped to <= horizontal, so sprays drape out and down along the arch, never above it.
#   avoid=dict(depth=1, clear=0.1, step=12, max=90, stems=False, stem_r=1.0, stem_lean=(1.2, ..., 2.0), plate=flare h,
#       props=True, prop_clear=0.1, prop_depth=2, late_seat=True) (opt-in; bark through bark at the source, while the
#       skeleton grows; checked on the mesh by `bark_clash.py`): every limb of depth <= `depth` is tested against the
#       tubes grown before it (capsules: radii + clear m; not its parent / ancestors within its fork zone, not a sibling
#       where both lie in their fork zones = the crotch) and, if it runs into one, swung round its parent by
#       +-step, +-2 step, ... up to max deg (same draws, seed and noise), first clear wins, else the least overlap.
#       stems: a ground stem that shares space with an earlier one above `plate` m (the fused root foot) leans further
#       out (drawn lean x stem_lean); stem_r scales its test radius (fluted stems). props: each K3 limb group (pillars,
#       aerial-root curtains) must clear every other tube of depth <= prop_depth and every prop placed before it, else
#       slides along its limb to the nearest clear spot within `at` (or the prop's own `slide`=(lo, hi) range), else is
#       dropped. late_seat: the K3 tops re-seat on the meshed chain head after merge, sag, smooth and taper (not before
#       the smooth), the flared collar moved whole (rigid), seat_drop x r under the axis. STAT avoid {...} counts what
#       moved. Off = identical builds (no extra draws). A mesh clean in 3D can still read as clipping on screen: check
#       multi-stem trees with `bark_clash_check.py --sil` (stems / big limbs crossing in silhouette).
#   levels[0] fan=<deg> (opt-in, whorl levels on off-centre stems; multi-stem groves): the whorl opens away from the
#       tree centre, its limbs spread fan deg around the stem's outward azimuth (drawn jitter x fan_jitter kept), so no
#       limb (nor a stem's merged continuation) heads back over the centre across a neighbour stem: BanyanGrove r5 v2.
#       plane_mid=True (opt-in, odd whorl, fan_jitter 0): the middle limb of each stem's fan grows in the stem's own
#       vertical plane (kit grow `plane`: no sideways noise or wave sway; never swung by avoid), its angle drawn from
#       mid_ang (steeper than the side limbs, so the merge continues the stem into it): the stem stays planar.
#       side_r=<k> (opt-in, with plane_mid): the fan's side limbs take k instead of the level's r (the middle one keeps
#       r): thinner side limbs leave the stem as branches, not as beams butted onto it (BanyanGrove v3.1). No draws.
#   levels[i] base_flare=dict(k=1.35, h=2.5) (opt-in, mesh only): each limb of that level is meshed with its base ring
#       and a ring where its axis leaves the parent (parent radius out) k x as wide, easing back to its own radius h x
#       its radius further on: a flared socket, not a flat sawn seam where a thick limb leaves its stem near 90 deg
#       (BanyanGrove v3.1). Skeleton, cards, children and draws unchanged: off = identical builds.
#       base_flare sink=<f>, steps=<n> (opt-in; review banyan_v3_1: the k x ring at the stem wall stood 6-8 cm proud of
#       it, a hard rim read as a sleeve / sawn log end): the k x ring is sunk to the farthest point of the limb's first
#       segment where it lies wholly within f x the parent chain's radius (inside its facets and flutes), and n rings
#       ease concavely (r x (1 + (k - 1)(1 - j / (n + 1))^2)) from where the limb axis leaves the parent to the plain
#       ring h x the radius past it: only the cone through the wall shows (BanyanGrove v3.2: sink 0.75, steps 2; bark_clash
#       `socket_rims` / runner `--rim`). along=<e> (opt-in, with sink): the flare's section is e x as long along the
#       parent's axis (fit tested on that ellipse), stretched on the meshed tube up to the plain ring (flare_stretch):
#       a collar running up and down the stem, not a round sleeve (v3.2: 1.6). Mesh only, no draws: off = identical.
#   stem_plane=dict(az=<deg>) (opt-in): stems evenly round from az with no azimuth jitter (the draw kept) and no
#       sideways noise: each stem is a planar curve in its vertical lean plane. Two stems = one plane (a V): their
#       picture from any eye outside the plane is a projective image of the plane, so they never cross on screen from
#       any direction (BanyanGrove v3; `bark_clash_check.py --sil --az-step 10 --dists 8,12,20`). Off = identical builds.
#   kid_cap=dict(k=0.8, depth=2) (opt-in): after merge / sag / smooth / taper, a child of depth >= `depth` thicker than
#       k x the tube its base sits on there (a shoot near a limb tip the merge blend or end taper thinned) is scaled down
#       its whole length to that; hosts first, so its own shoots follow (BanyanGrove v3: 5-6 cm shoots 1-3 cm out
#       through 4 cm limb tips). No draws: off = identical builds.
#   yaw=<deg> (opt-in): the finished skeleton turned about z (no draws): a placed tree faced to its set camera.
#   declip=dict(script=<declip.py>, margin=0.03, fuse=flare h, max_tilt=35, export=<dir>, apply=True)   bark-through-bark fix: after
#       merge/smooth/taper, limbs whose meshed tubes clash are tilted apart rigidly about their bases (fork zones and the
#       ground-stem root crown below `fuse` m are allowed overlap); see BoothAssets/Tools/trees/declip.py. Off = identical builds.
#   levels[i] floor=<m> (opt-in): a limb of that level that drops below `floor` m while descending ends at its last
#       point above it (the step under is not taken), radii tapered to its tip radius over the kept length; its
#       children grow on the shorter limb (same draws). Drooping limbs then end inside a low skirt instead of running
#       bare along the ground at the 0.25 m twig floor (Park Yew Y1). Off = identical builds.
#   sink=<m> (opt-in): every LOD mesh is lowered m just before the export (clipped hedges and edging planted on uneven
#       ground; the pack step keeps the depth under z 0 unscaled, so the shipped base sits m under the ground). Prints
#       STAT sink. Off = identical builds.
#   bury=1.5 (opt-in): depth of the cone that closes a child's base ring, behind the ring x its base radius (min 2 cm).
#       Thick limbs on a thin lobed 6-sided trunk poke the default cone out of the trunk's far side as a strap or
#       faceted wedge (BoothAssets BlackPine BP6); 0.25 keeps it inside. Mesh only, no draws: off = identical builds.
#   base_clamp=True (default; False = the old builds): after the tubes are meshed, `base_cones.clamp` pulls every child's
#       base cone (apex depth) and any ring corner that leaves the other tubes by > 2 mm back inside the parent tube,
#       using the parent's actual meshed ring (lobe, 4/3 sides, taper, merge, declip): no light wedge of cone faces on the
#       trunk's far side (BoothAssets olives 2026-10-23). Prints `STAT <name> base cones clamped N` only when it moves
#       something, so trees that never poked stay geometry-identical (the Lightmap UV is re-laid from the UVMap charts).
#   base_target_mm=<mm> (opt-in, shipped-scale mm; default 1.0): the depth the base-cone clamp pulls a child's ring and apex
#       inside the host tube. A cone triangle left 1 mm under a flat 4-sided host face lies within the z-fight tolerance
#       of it (JapaneseMapleWide limb-root socket, review jpmaple_family_1105 #3: 0.3 deg, 7-61 cm2 fight area); 2.5
#       keeps it below the 2 mm kit offset rule. Off = identical builds.
#   base_fix=True (default with base_clamp; False = the builds before 2026-10-26): after the clamp, `base_cones.contacts`
#       flags child limbs whose base floats > 1 mm clear of every other tube, and flat caps (cones the clamp closed flush)
#       showing >= 0.1 cm2 outside the other tubes. The flagged limb's MESHED axis (skeleton, cards, children unchanged)
#       gets its base on the parent's meshed axis and, for a flat cap, a base ring narrowed to 0.85^n x its radius that
#       widens back over 3 radii (n = passes it still shows, <= 4); the LOD is meshed again. Prints `STAT <name> base fix
#       moved N narrowed M passes P left [...]` only when it fires: trees without the defect stay geometry-identical.
#   levels[i] root_out=<k> (opt-in): every limb of that level is shifted rigidly k x the parent radius out along its own
#       radial (shape, noise and draws unchanged), so a thick limb (r 0.55 x trunk) leaves the trunk wall within the
#       trunk radius instead of running ~1.2 trunk radii inside it (BlackPine BP6, k 0.35 with bury 0.25: base ring
#       still inside the trunk). Its children and cards move with it. Off = identical builds.
#   lod1_cards (0.6), lod1_size (1.35)   LOD1 card count and size factors
#   lod1_subset=dict(keep=1.0, grow=1.0)   LOD1 = LOD0 thinned in place instead of rebuilt: same skeleton and card
#       draws, every other tube ring, lod1_sides, all tip cards plus a `keep` share of the rest, `grow` x larger and
#       unfolded. keep=1, grow=1 (bark-only LOD1) keeps the silhouette within a few cm; thinning cards opens holes.
#       Every LOD (always on): a card whose attach point lies farther than the tube radius from the axis of the tube
#       actually meshed is moved rigidly onto that axis, so its painted twig still leaves the 3D bark (snap_cards_to_bark;
#       0 tris). LOD1 every-other-ring chords hang off the full axis by up to ~45 cm on long curved limbs; on LOD0 only
#       cards of merged children whose head axis was smoothed move (a few cm).
#   bark_tile (0.6)   metres per bark texture repeat (use the scan's real width, e.g. 1.8 for Poly Haven barks)
#   bark_tile_min, bark_tile_r   repeat scaled by tube radius (bark_tile at >= bark_tile_r, down to bark_tile_min);
#       every tube also gets a random UV offset (seeded) so neighbouring limbs never repeat the same features
#   sides (7,5,4) / lod1_sides (5,4,3)   tube sides for trunk / inner levels / deepest level
#   smooth=dict(bend=12, depth=1, iters=2)   round the skeleton: corner-cut every bend sharper than `bend` deg on
#       branches of depth <= `depth` (iters passes, 1/4 cuts; ends kept). Adds rings only where limbs kink, so
#       gnarled olives read as curved wood instead of jointed sticks. Off by default (keeps old trees identical).
#   merge=dict(at=0.7, ang=50, blend=2, round=1, round_bend=20, depth=(0, 99), straighten=True)   sympodial joints:
#       a limb whose last fork is past `at` of its length continues into its best-aligned child as one tube (no
#       spike past the fork); see merge_continuations(). Recommended for every new tree.
#       relax=dict(w=0.5, iters=2, span=2, min=12, keep=1, depth=(0, 99)) (opt-in; depth: only chains whose head is in that depth range are relaxed; `relax` may be a list of such dicts, the first whose depth range holds the chain applies; keep=2 holds the first and last two points, so the chain's end directions and the parents' merge swing are unchanged): after the swing and the corner cut, the sharpest bend within the joint
#       window (when over `min` deg) is smoothed by pulling the points within `span` rings of it toward their neighbours' midpoints
#       (`iters` passes of weight `w`): a 40-50 deg merge elbow spreads over ~4 rings with NO added rings (a corner cut adds one
#       ring per pass). Moves the chain up to ~0.2 m at the joint; every branch rooted on it moves rigidly with the nearest chain
#       point (subtree, cards follow), so no shoot is left beside the thinned tube. Off = identical builds.
#       ang0=<deg> (opt-in, depth 0 in `depth`): a stem continues into its best-aligned top limb up to ang0 deg off its
#       end without swinging it (stem_cont: the stem ends inside that limb, no drum top; the chain tapers like a limb,
#       a keep_rings limb's chain keeps its LOD1 rings where the axis turns > 8 deg only (keep_rings "bends"); stem_dome
#       then only shapes stems that did not continue; the flute fades out 0.6 m
#       below the joint, which is corner-cut round0 times, default `round`). Off = identical builds.
#   sag=dict(depth=1, thr=10, dev=0.2, span=3.0, amp=0.08, at=0.45) (opt-in): a near-level run of a merged chain whose
#       head depth is `depth` (or in (lo, hi)) (chord within thr deg of horizontal, heights within dev m of the chord,
#       >= span m: on its pillars it reads as a beam and posts) dips amp x the run length at `at` of it, straight down
#       and back up (a sag with a mid-span bend; a ring is added at the dip unless one lies within snap (0.15) x the
#       run of it). See sag_runs(). Off = identical builds.
#   lod1_mindepth   LOD1 drops the deepest level and roots its cards on this depth
#   lods=[dict(rings, sides, grow, maxdepth | drop, min_r[, segs, fold, base]), ...] (--lods; default LOD_LEVELS)   far
#       <Species>_Tree_LOD2, _LOD3 built from the LOD1's skeleton and card draws (see make_lod lv); the hidden-card cull
#       (BoothAssets lod1_cull_cards.py --lod N --keep-cards K) then thins their cards by visibility. Rosette crowns:
#       segs (opt-in) = every frond resampled to that many segments, width x grow, folded by fold (default 0 = unfolded)
#       (frond lod); the cull then keeps whole fronds (lod1_cull_cards.py --components). Without segs a rosette far
#       level is the full LOD0 crown. base (opt-in, default 1) = the far frond's base row width share, its UVs cropped
#       alike: an unfolded strip has no midrib vertex, so a full-width base row puts its corners W/2 out from the trunk.
#       flare=False (opt-in) = that level's stems are meshed without the flare (no widening, no step rings, no skirt;
#       the stem starts at its ground point): small plants whose many flared stems cost more than the far level saves.
#       stem_r=k (opt-in) = that level's depth-0 stems meshed k x thicker (mesh only; the skeleton, cards and attach are
#       unchanged): 3-sided far petioles keep the silhouette width of LOD0's 6-sided ones (Ground3D r1 LOD coverage).
#       props (opt-in, default off) = K3 pillar roots that reach the ground stay meshed whatever maxdepth / min_r drop
#       (hanging curtains follow the normal rule).
#       keep=[(x, y, z), ...] (opt-in) = the branch whose tip is nearest each point (built m, at most 0.5 m off) stays
#       meshed whatever maxdepth / min_r drop: a thin limb carrying a pad clear of the crown (else the pad floats).
#   clear_drop (0)   drop a branch the keep-out volumes cut to less than this share of its length
#   limbs=[dict(root, tip, r=(r0, r1), gnarl, children, arch, epiphytes)]   explicit limbs (tree-local, root on the
#       trunk at root.z; arch m upward bow; epiphytes = hanging cards along it)
#       that ignore the keep-out volumes and keep their end radius (e.g. a limb carrying a hanging pod)
#       leafy=dict(t=(lo, hi), w=1.0) (opt-in, with children=False): the limb itself carries crown cards over t of its
#       length like a twig (w x its length in the draw), so one tube makes a whole leaf pad where the crown has a bay
#   screens=[dict(centre, size=(w, h, d), facing (deg, local), count, card, twigs, r)]   a dense foliage mass hung
#       from two short limbs over the box (hanging twigs packed with cards), LOD0 only
#   fork=dict(n, ang, len, r, tip, gnarl, up)   decurrent crown: a leader continues the trunk, n-1 major limbs leave
#       over its top 3-10 %
#       (they get the next levels' children; the trunk is not tapered to a tip)
#   side=[dict(..., grow=True)]   trunk limbs at absolute heights that get the next levels' children (real branches)
#   crown per_tip (k), tip_from (0.55)   k cards on the outer part of every leaf-bearing branch: dense clusters with
#       gaps between them (count is then the result, not a target)
#   crown mode "cane" (tree_flowers.cane_strips): unbranched leafy canes (ocotillo): on every meshed ring segment of a ground
#       stem two crossed quads along the segment show one whole cane cell, so the leaves follow the cane however it weaves.
#       cells, w (m, width of the quads, the same in every level), start (m above ground), seed. count 0.
#   crown tip_even=True (opt-in, with per_tip): one card per equal share of the leafy length instead of free random places
#       (ocotillo canes: leafy strips end to end, no bare stretch), up to `tip_to` (0.98; with `tip_t` = 1 - card / cane
#       length no strip runs on past the cane). Same single draw per card; off = identical builds.
#   crown stem_tip=dict(n, len=1.0, rise=0.4, to=0.98) (opt-in)   n cards on the top `len` m (up to arc fraction `to`; the
#       first card exactly at `to`) of every stem (depth 0) whose top is
#       above minz, spread out round the leader (random heading, `rise` up per 1 out; the stem's own up direction would
#       stand them edge-on as a spike): the leader ends in a leaf rosette like the limb tips (Terminalia pagoda tiers).
#       Off = identical builds.
#       stem_tip mid=dict(n=8, t=(0.45, 0.85), rise=0.4, seed=7951) (opt-in): n more cards per stem, stratified over
#       the arc fractions t of the stem's whole chain (a stem_cont leader runs on into its merged limb), random heading
#       and `rise` as above, above minz; placed after every other card with their own random sequence, so no other
#       card moves (BanyanGrove v3.2, review banyan_v3_1 nit 3: the rising leader bare through the crown gap).
#       Off = identical builds.
#   crown stem_cover=dict(n=24, t=(0.4, 0.97), lean=(8, 20), dir=1, size=0.6, seed=8011,
#       leader=dict(n=3, len=0.6, lean=(3, 10), size=1.0)) (sprig, opt-in; hang_side conifers, Norway spruce 2026-11-13):
#       every hang_side card lies along its limb and points away from the trunk, so from any side the upper stem shows
#       as a bare pole between the cards (they are edge-on where a limb points at the eye) and the leader ends as a bare
#       rod (final-reviewer promo F1). n cards per stem (depth 0, top above minz), stratified over the stem's arc
#       fractions t, golden-angle headings, each rooted on the stem axis and lying along it: d = dir x UP tipped `lean`
#       deg out toward its heading (dir 1 up, -1 hanging down), length = crown size x size_top as for every card x
#       `size`; hang_side rolls them (card face across the heading, +u side out). leader: n cards rooted `len` m below
#       the top of every stem, pointing up (`lean` deg out, headings evenly round), length x `size`: an upright needled
#       leader instead of a bare rod. Exact directions (no tilt / upbias draw) and max_rise / max_fall don't apply to
#       these cards. LOD1 subset / far levels keep every card (twins); a plain LOD1 scales n by lod1_cards (leader kept).
#       Own random sequence (seed), placed last: every other card stays put. Off = identical builds.
#   lianas=dict(n, z=(lo, hi), r=(lo, hi), twist, segs)   thin vine stems climbing the trunk from the waterline
#   leaf_cluster (None) m, leaf_crown_mix (0.35)   per-clump leaf normals (tree_normals cluster mode) instead
#       of one crown dome; use with matte foliage so crowns do not shade as one bubble with a bright rim
#   bark_tex (= tex)   bark texture set name when several leaf sets share one bark
#   bark_macro=dict(scale, amount)   low-frequency value variation baked into the vertex colour of the bark
#       (multiply in the bark shader; leaves get white); breaks the tiling over big trunks
#   levels[i] segs (4 on the first level, else 3): segments per limb (fewer = cheaper bark on many-limbed conifers)
#   levels[i] golden=<deg> (opt-in): limb (or whorl) j leaves at golden + j x 137.5 deg around its parent instead of a
#       random azimuth (the random draws are kept, so every other draw is unchanged): one limb per height (`whorl` 1)
#       then never leaves a 90 deg sector empty over several limbs (Park Linden P1 "stacked pads", 2026-11-20)
#   conifers: levels[i] whorl=k (k limbs per height, evenly around the parent), ang_end=(lo, hi) (angle range at
#       at[1]; `ang` holds at at[0]: drooping low limbs, rising top ones), up_end (up bias ramps from `up` to it
#       along each limb: drooping tips); crown size_top (card size x this at `height`, spire), ground (m, hanging
#       cards shrink/skip to stay above it); proxy="cone"; proxy="dome" (opt-in, ground mounds): ellipsoid normals
#       centred at 0.35 of the leaf height with an up bias (tree_normals DOME_C / DOME_UP), so the side and back
#       cards of a mound shade grey, not black; other proxies unchanged
#   proxy="slab" (opt-in; clipped hedge sections that butt into a run, Park YHC2 / PHC2): ellipsoid normals whose
#       long-axis component fades to 0 toward the long faces and the top (tree_normals SLAB), so every face shades
#       alike along the whole section and a run shows no light/dark step at its joints; other proxies unchanged
#   bend (0.0)   upward pull per stem segment (a leaning palm trunk curving up), stem_segs (6) segments per stem
#   stem_curve=dict(keys=[(f, deg), ...], foot_split=2)   opt-in, replaces `bend` for the stems: each stem's tilt from
#       vertical follows the keys (f = arc fraction 0..1, smoothstep between keys), scaled per stem by its drawn lean
#       (atan(le) / atan(mid of `stems` lean range)), toward its lean azimuth: an upright foot that enters the ground
#       without ring shear, a leaning run, a top that turns up under the head (palms: CoconutPalmLean review 2026-10-30).
#       foot_split: the first k segments are halved (k extra rings) so the foot-to-lean bend is not one kink
#   stem_profile=dict(keys=[(f, mult), ...]) (opt-in): every stem's radius (after the r0 -> r1 taper) x mult at arc
#       fraction f, smoothstep between keys: palm swellings (royal palm mid-trunk bulge, bottle palms). The flare
#       still applies at the foot. No random draws: off = identical builds. rings=[f, ...] (opt-in): a ring is added at
#       these fractions and kept on every level (a short collar between two regular rings); first=True (opt-in): only stem 0.
#   stem_dome=<k> (opt-in, taper trees): depth-0 stems skip the end taper (by default a stem narrows to a 3 mm spear
#       from ~0.9 of its length, so a whorl of thick limbs near the top leaves a cone and the limbs cross at a point)
#       and end in a low dome k x the end radius high, inside the limbs (banyan: the limbs leave a broad drum top, as
#       a forked trunk's crotch dome). Off = identical builds. stem_dome=dict(k, shoulder=(hk, rk)): the same dome,
#       plus a mesh-only shoulder ring hk x k x r above the end ring at rk x r (a rounded top, not a squared drum).
#   crown mode "rosette" (palms, tree ferns, bananas): fronds radiating from every stem top; see rosette_crown()
#       and SKILL.md. levels=[] allowed (no branches); suckers = `side` limbs at the trunk base (each its own head),
#       rosette `head_pow` (opt-in) shrinks small heads' frond counts (x sc^head_pow) and zones. crown atlas=True|[cells] (twig/ellipsoid/spindle): each card
#       shows one cell of <tex>_Leaves_Cards.json; tangent (0..1, ellipsoid): cards lie along the shell (topiary)
import bpy, bmesh, math, random, itertools, sys, os
from mathutils import Vector, Quaternion, noise

argv = sys.argv[sys.argv.index("--") + 1:]
def _opt(k, d=None): return argv[argv.index(k) + 1] if k in argv else d
NAME = argv[0]; LOD1 = "--lod1" in argv; LODS_ON = "--lods" in argv; QA = _opt("--qa"); QA = QA and os.path.abspath(QA)  # Blender resolves relative render paths oddly
TEXDIR = os.path.abspath(_opt("--tex", ".")) + "/"
OUT = os.path.abspath(_opt("--out", ".")) + "/"
SRC = os.path.abspath(_opt("--blend", OUT)) + "/"
os.makedirs(SRC, exist_ok=True); os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tree_normals import transfer_crown_normals, leaf_normal_spread, own_leaf_normals
from tree_checks import floating_bark_components, floating_islands
import base_cones, tree_flowers
BASE_TARGET0 = base_cones.TARGET  # default clamp depth (m, shipped scale); CFG base_target_mm overrides
from tree_uv import cylinder_uvs, stretch_stats
import lightmap_uv
import json, statistics
import numpy as np
UP = Vector((0, 0, 1))
# --lods far levels (LODGroup LOD1 / LOD2 of a pack whose LOD0 is this builder's culled LOD1): lighter bark (every
# `rings`-th ring, `sides`), small branches dropped, every card kept `grow` x larger about its twig base, unfolded.
LOD_LEVELS = [dict(rings=2, sides=(4, 3, 3), drop=1, grow=1.15),
              dict(rings=3, sides=(4, 3, 3), maxdepth=1, min_r=0.3, grow=1.4)]
# --------------------------------------------------------------------------- species
# stems: (count, lean range, length range, r0, r1, gnarl, base spread)
# levels: list of dicts for child levels: n children, at (fractions along parent), ang (deg from
#   parent dir toward outward), len range, r (fraction of parent end radius), tip radius, gnarl, up bias
# crown: 'twig' (cards on depth>=1 twigs above minz) or 'shell' (cards on a shape surface)
CFG = {
 "JapaneseMaple": dict(height=3.6, width=4.4,
    stems=(3, (0.45, 0.6), (1.5, 1.7), 0.1, 0.065, 0.25, 0.06),
    levels=[dict(n=3, at=(0.55, 1.0), ang=(45, 65), len=(1.1, 1.45), r=0.75, tip=0.4, gnarl=0.3, up=0.02),
            dict(n=3, at=(0.4, 1.0), ang=(35, 60), len=(0.6, 0.9), r=0.6, tip=0.01, gnarl=0.35, up=0.0)],
    crown=dict(mode="twig", minz=1.3, count=470, size=0.78, flat=0.7, fold=0.08, out=0.9, upr=(-0.1, 0.45)),
    seed=39, tex="JapaneseMaple", proxy="hull"),
 "ItalianCypress": dict(height=5.0, width=1.15,
    stems=(1, (0.0, 0.02), (4.4, 4.4), 0.13, 0.03, 0.03, 0.0),
    levels=[dict(n=12, at=(0.12, 0.92), ang=(18, 30), len=(0.45, 0.8), r=1.6, tip=0.01, gnarl=0.1, up=0.05)],
    crown=dict(mode="spindle", z0=0.45, z1=4.8, rmax=0.56, peak=0.33, count=500, size=0.7, fold=0.1),
    seed=37, tex="ItalianCypress", proxy="capsule", len_taper=0.6),
 "BirchClump": dict(height=5.0, width=3.0, lobe=0.08,
    stems=(5, (0.1, 0.22), (3.1, 3.4), 0.075, 0.035, 0.12, 0.12),
    levels=[dict(n=3, at=(0.5, 1.0), ang=(30, 45), len=(0.8, 1.15), r=0.8, tip=0.45, gnarl=0.3, up=0.0),
            dict(n=2, at=(0.5, 1.0), ang=(40, 70), len=(0.45, 0.7), r=0.6, tip=0.008, gnarl=0.35, up=-0.12)],
    crown=dict(mode="twig", minz=2.6, count=340, size=0.72, flat=0.15, fold=0.1, out=0.7, upr=(-0.7, 0.3)),
    seed=26, tex="BirchClump", proxy="hull"),
 "Ficus": dict(height=3.6, width=3.0, lobe=0.08,
    stems=(1, (0.04, 0.06), (1.55, 1.55), 0.12, 0.09, 0.08, 0.0),
    levels=[dict(n=5, at=(0.85, 1.0), ang=(35, 55), len=(0.8, 1.0), r=0.8, tip=0.45, gnarl=0.25, up=0.04),
            dict(n=2, at=(0.6, 1.0), ang=(30, 55), len=(0.45, 0.65), r=0.6, tip=0.01, gnarl=0.3, up=0.0)],
    crown=dict(mode="ellipsoid", c=(0, 0, 2.45), rad=(1.45, 1.45, 1.12), count=500, size=0.68, fold=0.1, flat=0.0),
    seed=11, tex="Ficus", proxy="ellipsoid"),
 "StonePine": dict(height=5.0, width=5.0,
    stems=(1, (0.14, 0.18), (2.8, 2.8), 0.17, 0.11, 0.12, 0.0),
    levels=[dict(n=5, at=(0.8, 1.0), ang=(45, 62), len=(1.3, 1.7), r=0.72, tip=0.4, gnarl=0.2, up=0.03),
            dict(n=2, at=(0.6, 1.0), ang=(35, 60), len=(0.7, 1.0), r=0.6, tip=0.012, gnarl=0.25, up=0.0)],
    crown=dict(mode="ellipsoid", c=(0, 0, 4.0), rad=(2.45, 2.45, 0.5), count=500, size=0.95, fold=0.08, flat=0.75),
    seed=29, tex="StonePine", proxy="ellipsoid"),
 # --- olive set: six big ancient olives, all multi-trunk with gnarled lobed bases, all sharing the
 # Olive materials. Leaves are sprig cards (crown mode "sprig") whose stem base is buried on a
 # branch axis; every branch end is cone-capped. Crowns are irregular clumps on the limbs.
 "Olive": dict(height=6.0, width=7.0, lobe=0.32, caps=True, taper=True,
    stems=(3, (0.35, 0.5), (2.4, 2.7), 0.24, 0.13, 0.3, 0.16),
    levels=[dict(n=2, at=(0.55, 1.0), ang=(40, 60), len=(1.4, 1.8), r=0.75, tip=0.5, gnarl=0.3, up=0.12),
            dict(n=2, at=(0.4, 1.0), ang=(30, 50), len=(0.8, 1.1), r=0.75, tip=0.4, gnarl=0.35, up=0.06),
            dict(n=2, at=(0.4, 1.0), ang=(30, 55), len=(0.45, 0.6), r=0.65, tip=0.01, gnarl=0.4, up=0.03)],
    crown=dict(mode="sprig", minz=2.5, mindepth=2, count=380, size=0.75, fold=0.1, tilt=0.8, upbias=0.3),
    seed=None, tex="Olive", proxy="ellipsoid", len_scale=1.6),
 "OliveAncient": dict(height=5.8, width=8.5, lobe=0.36, caps=True, taper=True, outward=0.25,
    stems=(5, (1.0, 1.3), (2.5, 2.8), 0.24, 0.12, 0.34, 0.2),
    levels=[dict(n=2, at=(0.6, 1.0), ang=(30, 50), len=(1.3, 1.6), r=0.75, tip=0.5, gnarl=0.32, up=0.12),
            dict(n=2, at=(0.4, 1.0), ang=(30, 55), len=(0.6, 0.85), r=0.75, tip=0.4, gnarl=0.4, up=0.05),
            dict(n=1, at=(0.4, 1.0), ang=(30, 55), len=(0.4, 0.55), r=0.65, tip=0.01, gnarl=0.4, up=0.03)],
    crown=dict(mode="sprig", minz=2.4, mindepth=2, count=630, size=0.85, fold=0.0, tilt=0.8, upbias=0.3,
        fill=dict(frac=0.45, mindepth=0, size=1.2, inward=0.8)),
    seed=None, tex="Olive", proxy="ellipsoid", len_scale=1.6),
 "OliveStandard": dict(height=6.0, width=7.0, lobe=0.34, caps=True, taper=True, outward=0.25,
    stems=(4, (0.6, 0.8), (2.7, 3.0), 0.22, 0.12, 0.33, 0.18),
    levels=[dict(n=2, at=(0.55, 1.0), ang=(35, 55), len=(1.2, 1.5), r=0.75, tip=0.5, gnarl=0.32, up=0.12),
            dict(n=2, at=(0.4, 1.0), ang=(30, 55), len=(0.6, 0.85), r=0.75, tip=0.4, gnarl=0.4, up=0.05),
            dict(n=1, at=(0.4, 1.0), ang=(30, 55), len=(0.4, 0.55), r=0.65, tip=0.01, gnarl=0.4, up=0.03)],
    crown=dict(mode="sprig", minz=2.6, mindepth=2, count=630, size=0.85, fold=0.0, tilt=0.8, upbias=0.3,
        fill=dict(frac=0.45, mindepth=0, size=1.2, inward=0.8)),
    seed=None, tex="Olive", proxy="ellipsoid", len_scale=1.6),
 "OliveSplitLean": dict(height=6.0, width=7.0, lobe=0.34, caps=True, taper=True, outward=0.25, lean_dir=0.6, lean_fan=0.45,
    stems=(3, (0.6, 0.8), (2.6, 2.9), 0.24, 0.13, 0.34, 0.15),
    levels=[dict(n=2, at=(0.55, 1.0), ang=(35, 55), len=(1.2, 1.5), r=0.75, tip=0.5, gnarl=0.32, up=0.12),
            dict(n=2, at=(0.4, 1.0), ang=(30, 55), len=(0.6, 0.85), r=0.75, tip=0.4, gnarl=0.4, up=0.05),
            dict(n=2, at=(0.4, 1.0), ang=(30, 55), len=(0.4, 0.55), r=0.65, tip=0.01, gnarl=0.4, up=0.03)],
    crown=dict(mode="sprig", minz=2.5, mindepth=2, count=630, size=0.85, fold=0.0, tilt=0.8, upbias=0.3,
        fill=dict(frac=0.45, mindepth=0, size=1.2, inward=0.8)),
    seed=None, tex="Olive", proxy="ellipsoid", len_scale=1.6),
 "OliveTallFour": dict(height=6.5, width=7.0, lobe=0.3, caps=True, taper=True,
    stems=(4, (0.3, 0.45), (3.2, 3.6), 0.2, 0.1, 0.28, 0.16),
    levels=[dict(n=2, at=(0.55, 1.0), ang=(35, 55), len=(1.2, 1.6), r=0.75, tip=0.5, gnarl=0.3, up=0.08),
            dict(n=2, at=(0.4, 1.0), ang=(30, 55), len=(0.6, 0.9), r=0.75, tip=0.4, gnarl=0.35, up=0.05),
            dict(n=1, at=(0.4, 1.0), ang=(20, 40), len=(0.35, 0.5), r=0.65, tip=0.01, gnarl=0.4, up=0.03)],
    crown=dict(mode="sprig", minz=2.8, mindepth=2, count=600, size=0.85, fold=0.0, tilt=0.8, upbias=0.3,
        fill=dict(frac=0.35, mindepth=1, size=1.15)),
    seed=None, tex="Olive", proxy="ellipsoid", len_scale=1.6),
 "OliveVase": dict(height=6.2, width=8.0, lobe=0.3, caps=True, taper=True,
    stems=(6, (0.45, 0.6), (2.7, 3.0), 0.18, 0.1, 0.3, 0.22),
    levels=[dict(n=2, at=(0.6, 1.0), ang=(35, 55), len=(1.2, 1.5), r=0.75, tip=0.5, gnarl=0.3, up=0.1),
            dict(n=2, at=(0.4, 1.0), ang=(30, 55), len=(0.6, 0.85), r=0.75, tip=0.4, gnarl=0.4, up=0.05),
            dict(n=1, at=(0.4, 1.0), ang=(30, 55), len=(0.4, 0.55), r=0.65, tip=0.01, gnarl=0.4, up=0.03)],
    crown=dict(mode="sprig", minz=2.6, mindepth=2, count=630, size=0.85, fold=0.0, tilt=0.8, upbias=0.3,
        fill=dict(frac=0.35, mindepth=1, size=1.15)),
    seed=None, tex="Olive", proxy="ellipsoid", len_scale=1.6),
 # --- birch variants (share BirchClump textures/materials) ---
 "BirchSingle": dict(height=5.0, width=2.2, lobe=0.03,
    stems=(1, (0.02, 0.05), (4.0, 4.0), 0.11, 0.035, 0.06, 0.0),
    levels=[dict(n=16, at=(0.3, 0.97), ang=(40, 60), len=(0.55, 1.0), r=1.6, tip=0.008, gnarl=0.25, up=-0.03)],
    crown=dict(mode="ellipsoid", c=(0, 0, 2.95), rad=(1.0, 1.0, 1.75), count=480, size=0.6, fold=0.1, flat=0.0, under=False),
    seed=None, tex="BirchClump", proxy="ellipsoid"),
 "BirchWeeping": dict(height=4.8, width=3.6, lobe=0.03,
    stems=(3, (0.14, 0.26), (3.1, 3.5), 0.085, 0.04, 0.1, 0.1),
    levels=[dict(n=4, at=(0.45, 1.0), ang=(45, 70), len=(0.8, 1.1), r=0.75, tip=0.4, gnarl=0.25, up=-0.02),
            dict(n=3, at=(0.3, 1.0), ang=(70, 100), len=(1.5, 2.1), r=0.6, tip=0.006, gnarl=0.08, up=-0.55)],
    crown=dict(mode="twig", minz=1.0, count=410, size=0.72, flat=0.0, fold=0.1, out=0.12, upr=(-2.5, -1.4)),
    seed=None, tex="BirchClump", proxy="hull"),
}
if _opt("--config"):
    _ns = {}; exec(open(_opt("--config")).read(), _ns); CFG.update(_ns["CFG"])
CFG = CFG[NAME]
TEXN = CFG["tex"]
import tree_uv
if "bark_tile" in CFG:  # metres per bark texture repeat (default tree_uv.TILE 0.6; scans of known size: their width)
    tree_uv.TILE = CFG["bark_tile"]
if "bark_tile_min" in CFG:  # repeat scales with tube radius: bark_tile at bark_tile_r and above, bark_tile_min on twigs
    tree_uv.TILE_MIN = CFG["bark_tile_min"]; tree_uv.TILE_R = CFG.get("bark_tile_r", 1.0)
if CFG.get("flare"):  # flared stem bases keep the plain stem's wraps and repeat (no texture shear over the flare)
    tree_uv.FLARE_H = CFG["flare"].get("h", 0.35)
BARKN = CFG.get("bark_tex", TEXN)  # bark texture set may differ from the leaf set
TEX = TEXDIR

# mathutils.noise.noise_vector() is randomised per Blender session (verified: three runs, three results),
# so skeletons use three offset samples of the deterministic noise.noise() instead.
def det_noise_vector(x):
    return Vector((noise.noise(x), noise.noise(x + Vector((31.4, 0, 0))), noise.noise(x + Vector((0, 47.1, 0)))))

def shell_rho(q, R, S):
    """Level function of an opt-in `hug` / crown `surface` shell with `p` or `shape` set (q = point - c): homogeneous of
    degree 1 (rho(t q) = t rho(q)), 1 on the shell, so a point goes back onto level `at` radially from c. p (superellipsoid
    |x/rx|^p + |y/ry|^p + |z/rz|^p, p 6-10 = a clipped box: flat faces, rounded edges); shape "cone" (c = the base centre
    on the ground, rad = (base rx, base ry, height): r/rb + z/h, a cylinder under c: a clipped cone)."""
    if S.get("shape") == "cone":
        return math.hypot(q.x / R[0], q.y / R[1]) + max(0.0, q.z / R[2])
    p = S.get("p", 2.0)
    return (abs(q.x / R[0]) ** p + abs(q.y / R[1]) ** p + abs(q.z / R[2]) ** p) ** (1.0 / p)

def shell_grad(q, R, S):
    """Outward (unnormalised) gradient of shell_rho."""
    if S.get("shape") == "cone":
        rr = max(1e-9, math.hypot(q.x / R[0], q.y / R[1]))
        return Vector((q.x / (R[0] ** 2 * rr), q.y / (R[1] ** 2 * rr), 1.0 / R[2] if q.z > 0 else 0.0))
    p = S.get("p", 2.0)
    f = lambda v, r: math.copysign(abs(v / r) ** (p - 1) / r, v)  # noqa: E731
    return Vector((f(q.x, R[0]), f(q.y, R[1]), f(q.z, R[2])))

def clamp_m3(SF):
    """crown surface clamp_m as (x, y, z) metres (a number = the same on every axis)."""
    m = SF["clamp_m"]
    return tuple(m) if isinstance(m, (tuple, list)) else (m, m, m)

def end_yaw_q(A, EY):
    """crown surface end_yaw=(lo, hi): the turn about the vertical through a card's root A on an end face, lo..hi deg
    with a +- sign, both from a hash of A (no random draws)."""
    h = math.sin(A.x * 93.989 + A.y * 67.345 + A.z * 24.123) * 24634.6345; h -= math.floor(h)
    s = math.sin(A.x * 41.317 + A.y * 11.719 + A.z * 83.071) * 13758.917; s -= math.floor(s)
    return Quaternion(UP, math.radians(EY[0] + (EY[1] - EY[0]) * h) * (1.0 if s < 0.5 else -1.0))

class Br:
    def __init__(s, pts, radii, depth): s.pts, s.radii, s.depth = pts, radii, depth

def _in_poly(x, y, poly):
    inside = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1): inside = not inside
    return inside

def _seg_dist2(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy
    t = 0.0 if L < 1e-12 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L))
    return (px - ax - t * dx) ** 2 + (py - ay - t * dy) ** 2

_CLEAR_BOX = {}

def in_clear(p):
    """True if point p lies in a CFG['clear'] keep-out volume (deck prism + margin, or walkway capsule)."""
    for v in CFG.get("clear", ()):
        if "poly" in v:
            z0, z1 = v["z"]
            if not (z0 <= p.z <= z1): continue
            P = v["poly"]; m = v.get("margin", 0.0)
            bb = _CLEAR_BOX.get(id(v))
            if bb is None:
                bb = _CLEAR_BOX[id(v)] = (min(x for x, _ in P) - m, min(y for _, y in P) - m,
                                          max(x for x, _ in P) + m, max(y for _, y in P) + m)
            if not (bb[0] <= p.x <= bb[2] and bb[1] <= p.y <= bb[3]): continue
            if _in_poly(p.x, p.y, P): return True
            if m > 0 and any(_seg_dist2(p.x, p.y, *a, *b) <= m * m for a, b in zip(P, P[1:] + P[:1])): return True
        else:
            a, b = Vector(v["seg"][0]), Vector(v["seg"][1]); ab = b - a
            t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-12)))
            if (p - (a + ab * t)).length <= v["r"]: return True
    return False

def grow(start, direction, length, r0, r1, segs, depth, out, gnarl, up, seed, keep_out=True, up_end=None, flat=0.0, wave=None,
         plane=None, floor=None):
    # plane (opt-in, a unit normal): every step stays in the plane through `start` with that normal (noise and the wave's
    # sideways sway removed), so a stem / limb is a planar curve (BanyanGrove v3: two stems and their continuations in
    # one vertical plane never cross on screen from any viewpoint); None = the old path, identical draws
    # floor (opt-in, levels[i] floor=<m>): a limb that drops below `floor` m while descending ends there (the step that
    # would take it under is not taken) and its radii taper to its tip radius over the kept length, so a drooping limb
    # ends inside the skirt instead of running bare along the ground (Park Yew Y1); None = the old path, identical builds
    stopped = False
    pts, radii = [start.copy()], [r0]
    d = direction.normalized(); p = start.copy()
    if wave:  # opt-in (levels[i] wave): a sinuous limb rising and dipping (+ a sideways sway), own phases per limb
        wr = random.Random(seed * 59 + depth * 7 + 3); wph, wph2 = wr.uniform(0, 2 * math.pi), wr.uniform(0, 2 * math.pi)
        wside = Vector((-d.y, d.x, 0.0)); wside = wside.normalized() if wside.length > 1e-6 else Vector((1.0, 0.0, 0.0))
    for i in range(1, segs + 1):
        n = det_noise_vector(p * 1.7 + Vector((depth * 3.1, seed * 0.37, 0.5)))
        u = up if up_end is None else up + (up_end - up) * (i - 1) / max(1, segs - 1)  # up_end: bias ramps along it
        d = (d + n * gnarl + UP * u).normalized()
        if plane is not None: d = (d - plane * d.dot(plane)).normalized()
        if flat and Vector((d.x, d.y, 0.0)).length > 1e-6:  # flat: each segment levels out toward horizontal
            d = Vector((d.x, d.y, d.z * (1.0 - flat))).normalized()
        db = d
        if wave:  # the wave tilts this step only; the limb's own heading (gnarl / up drift) carries on underneath
            f = (i - 0.5) / segs
            wl = min(1.0, f / wave["lead"]) if wave.get("lead") else 1.0  # opt-in lead: the wave fades in over that
            # fraction of the limb, so it leaves its parent at its drawn angle (Banyan v3: a first step pitched level by
            # the wave ran across the trunk top as a band)
            d = (d + UP * wl * wave["amp"] * math.sin(2 * math.pi * wave["n"] * f + wph)
                 + wside * wl * (0.0 if plane is not None else wave.get("side", 0.0)) * math.sin(2 * math.pi * wave["n"] * 0.7 * f + wph2)).normalized()
        p = p + d * (length / segs)
        d = db
        if floor is not None and depth > 0 and p.z < floor and p.z < pts[-1].z:
            stopped = True; break  # opt-in floor: a descending limb ends above it
        if depth > 0: p.z = max(p.z, 0.25)  # drooping twigs never reach the ground
        HG = CFG.get("hug")
        if HG and HG.get("depth", (0, 0))[0] <= depth <= HG.get("depth", (0, 0))[1]:  # opt-in: slide along the shell
            c, R, at = Vector(HG["c"]), HG["rad"], HG.get("at", 0.92)
            rho = lambda x: Vector(((x.x - c.x) / R[0], (x.y - c.y) / R[1], (x.z - c.z) / R[2])).length
            q = pts[-1] - c
            g = Vector((q.x / R[0] ** 2, q.y / R[1] ** 2, q.z / R[2] ** 2))
            if HG.get("p") or HG.get("shape"):  # opt-in: superellipsoid (clipped box) / cone shell (shell_rho)
                rho = lambda x: shell_rho(x - c, R, HG); g = shell_grad(q, R, HG)  # noqa: E731
            if rho(pts[-1]) >= at * 0.98 and g.length > 1e-9 and d.dot(g) > 0:  # on the shell: tangential step only
                n = g.normalized(); t = d - n * d.dot(n)
                if t.length > 1e-6: d = t.normalized(); p = pts[-1] + d * (length / segs)
            if rho(p) > at:  # back onto the level surface (radially from c)
                p = c + (p - c) * (at / rho(p)); d = (p - pts[-1]).normalized()
        ri = r0 + (r1 - r0) * i / segs
        if keep_out and depth > 0 and CFG.get("clear") and (in_clear(p) or in_clear((p + pts[-1]) * 0.5) or in_clear(p + UP * ri)
                                               or in_clear(p - UP * ri) or in_clear(p + d * CFG.get("clear_pad", 0.0))):
            break  # keep-out volume: the branch ends before it (clear_pad m short, room for its tip card)
        pts.append(p.copy()); radii.append(r0 + (r1 - r0) * i / segs)
    if len(pts) < 2: return None
    if keep_out and depth > 0 and len(pts) < segs + 1 and (len(pts) - 1) / segs < CFG.get("clear_drop", 0.0):
        return None  # cut short by a keep-out volume: drop it rather than leave a stubby tapered cone
    if stopped: radii = [r0 + (r1 - r0) * k / (len(pts) - 1) for k in range(len(pts))]  # floor: tapered to its tip
    elif len(pts) < segs + 1: radii = [r0 + (radii[-1] - r0) * k / (len(pts) - 1) for k in range(len(pts))]
    b = Br(pts, radii, depth); out.append(b); return b

def grow_curve(start, az, scale, length, r0, r1, segs, out, gnarl, seed, SC):
    """A ground-rooted stem along a tilt profile (CFG stem_curve): the segment at arc fraction f points `tilt(f)` deg
    from vertical toward azimuth az, tilt(f) = smoothstep between the keys x `scale` (the stem's drawn lean over the
    family's middle lean); the first foot_split segments are halved. Radius tapers r0 -> r1 by arc fraction."""
    keys = sorted(SC["keys"])
    def tilt(f):
        if f <= keys[0][0]: return keys[0][1]
        for (fa, ta), (fb, tb) in zip(keys, keys[1:]):
            if f <= fb:
                t = (f - fa) / max(fb - fa, 1e-6); t = t * t * (3 - 2 * t); return ta + (tb - ta) * t
        return keys[-1][1]
    fs = [i / segs for i in range(segs + 1)]
    for i in range(min(SC.get("foot_split", 0), segs)): fs.append((i + 0.5) / segs)
    fs = sorted(fs); pts, radii = [start.copy()], [r0]; p = start.copy()
    hz = Vector((math.cos(az), math.sin(az), 0.0))
    for a, b in zip(fs, fs[1:]):
        e = math.radians(tilt((a + b) / 2) * scale)
        d = (hz * math.sin(e) + UP * math.cos(e))
        n = det_noise_vector(p * 1.7 + Vector((0.0, seed * 0.37, 0.5)))
        d = (d + n * gnarl).normalized()
        p = p + d * (length * (b - a)); pts.append(p.copy()); radii.append(r0 + (r1 - r0) * b)
    br = Br(pts, radii, 0); out.append(br); return br

def smooth_path(pts, radii, thr, iters):
    """Chaikin corner cut on interior points bending more than thr rad; first/last point stay put."""
    for _ in range(iters):
        np_, nr = [pts[0]], [radii[0]]
        for i in range(1, len(pts) - 1):
            a, b = pts[i] - pts[i - 1], pts[i + 1] - pts[i]
            if a.length < 1e-6 or b.length < 1e-6 or a.angle(b) <= thr:
                np_.append(pts[i]); nr.append(radii[i]); continue
            np_ += [pts[i] - a * 0.25, pts[i] + b * 0.25]
            nr += [radii[i] + (radii[i - 1] - radii[i]) * 0.25, radii[i] + (radii[i + 1] - radii[i]) * 0.25]
        np_.append(pts[-1]); nr.append(radii[-1])
        if len(np_) == len(pts): break
        pts, radii = np_, nr
    return pts, radii

def base_flare_axis(b, BF):
    """opt-in levels[i] base_flare=dict(k=1.35, h=2.5) (mesh only; skeleton, cards and children unchanged): the limb's
    base ring and a ring added where its axis leaves the parent tube (the parent chain's radius there along the axis)
    widen to k x their radius, and a ring added h x the limb radius further on is plain: a flared socket that eases
    into the limb, so a thick limb leaving its stem near 90 deg does not end in a flat sawn seam (BanyanGrove v3.1).
    Too short a first segment: the base ring only. sink=<f> (opt-in): the sunk flare of base_flare_sunk."""
    hp = getattr(b, "par", None)
    while hp is not None and getattr(hp, "merged_into", None) is not None: hp = hp.merged_into
    if hp is None or len(hp.pts) < 2 or len(b.pts) < 2: return b.pts, b.radii
    k, h = BF.get("k", 1.35), BF.get("h", 2.5)
    if BF.get("sink"): return base_flare_sunk(b, hp, k, h, BF["sink"], BF.get("steps", 1), BF.get("along"))
    rh = _near_axis(b.pts[0], hp.pts, hp.radii)[1]
    pts, radii = list(b.pts), list(b.radii); seg = (pts[1] - pts[0]).length
    s1 = rh; s2 = s1 + h * radii[0]
    if seg > s2 * 1.1:
        f1, f2 = s1 / seg, s2 / seg
        r1, r2 = (radii[0] + (radii[1] - radii[0]) * f for f in (f1, f2))
        pts[1:1] = [pts[0].lerp(pts[1], f1), pts[0].lerp(pts[1], f2)]; radii[1:1] = [r1 * k, r2]
    radii[0] *= k
    return pts, radii


def collar_axis(b, CO):
    """opt-in levels[i] / fork collar=dict(k=1.7, h=1.5) (a bare number = k): the limb's base ring (inside its parent, on the
    parent's axis) is k x wider and ONE plain ring is added h x the limb radius past where the limb leaves the parent tube
    (the parent chain's radius there): the limb swells over its first 0.2-0.4 m into a branch collar (one added ring, no
    wide ring at the wall). Without the added ring the first segment (a limb's whole first fifth, 1 m or more) tapers
    linearly from the wide base ring and reads as a fin. Too short a first segment: the wider base ring only."""
    k, h = (CO, 1.5) if not isinstance(CO, dict) else (CO.get("k", 1.7), CO.get("h", 1.5))
    pts, radii = list(b.pts), list(b.radii)
    hp = getattr(b, "par", None)
    while hp is not None and getattr(hp, "merged_into", None) is not None: hp = hp.merged_into
    if hp is not None and len(hp.pts) >= 2 and len(pts) >= 2:
        rh = _near_axis(pts[0], hp.pts, hp.radii)[1]; seg = (pts[1] - pts[0]).length; s2 = rh + h * radii[0]
        if seg > s2 * 1.1:
            f2 = s2 / seg
            pts.insert(1, pts[0].lerp(pts[1], f2)); radii.insert(1, radii[0] + (radii[1] - radii[0]) * f2)
    cm = CO.get("cmax") if isinstance(CO, dict) else None  # opt-in cmax: the base ring is at most cmax x the host's radius (never under the limb's own)
    if cm and hp is not None and len(hp.pts) >= 2 and len(pts) >= 2:
        k = max(1.0, min(k, cm * _near_axis(pts[0], hp.pts, hp.radii)[1] / max(radii[0], 1e-6)))
    radii[0] *= k
    return pts, radii


def base_flare_sunk(b, hp, k, h, f, steps, along=None):
    """base_flare sink=f (opt-in; review banyan_v3_1: the flared ring at the stem wall stood 6-8 cm proud of it as a hard
    rim, read as a sleeve or a sawn log end butted onto the stem). The widest ring (k x the limb radius) is sunk inside
    the host: the farthest arc along the limb's first segment at which that whole ring lies within f x the host
    chain's radius (f < 1 keeps it inside the host's facets, lobes and flutes). From where the limb axis leaves the
    host (s_w), `steps` rings ease concavely back to the limb radius, r x (1 + (k - 1)(1 - j / (steps + 1))^2), and a
    plain ring follows h x the limb radius past s_w. Only the cone through the wall shows: a buttressed root of the
    limb with no ring at the wall. Too short a first segment: the base ring only (k x, shrunk to fit inside).
    along=e (opt-in): the flare's cross-section is e x as long along the host's axis (a branch collar running up and
    down the stem, where the wall is straight, not round it, where a wide ring would stand proud); the fit is tested
    on that ellipse and b.bflare_prof is set for flare_stretch (mesh step after the tube)."""
    pts, radii = list(b.pts), list(b.radii); b.bflare_prof = None
    p0, p1 = pts[0], pts[1]; seg = (p1 - p0).length
    if seg < 1e-6: return pts, radii
    d = (p1 - p0) / seg
    u = d.cross(UP if abs(d.z) < 0.9 else Vector((1, 0, 0))).normalized(); v = d.cross(u); e = 1.0
    if along:
        ta = _near_axis(p0, hp.pts, hp.radii)[3]; ta = ta - d * ta.dot(d)
        if ta.length > 0.2: u = ta.normalized(); v = d.cross(u); e = along
    hr_in = [x * f for x in hp.radii]
    rad = lambda s: radii[0] + (radii[1] - radii[0]) * s / seg
    def fits(s, R):  # the whole ring of radius R (e x along the host axis) at arc s inside f x the host
        c = p0 + d * s
        return all(axis_gap(c + (u * (e * math.cos(a)) + v * math.sin(a)) * R, hp.pts, hr_in) <= 0.0
                   for a in (i * math.pi / 8 for i in range(16)))
    lo, hi = 0.0, seg  # s_w: where the limb axis leaves the host (bisection on the axis gap)
    if axis_gap(p0, hp.pts, hp.radii) >= 0.0: hi = 0.0
    elif axis_gap(p1, hp.pts, hp.radii) < 0.0: lo = seg
    for _ in range(30):
        if hi - lo < 1e-4: break
        m = 0.5 * (lo + hi)
        if axis_gap(p0 + d * m, hp.pts, hp.radii) < 0.0: lo = m
        else: hi = m
    sw = hi
    s_in = None  # the deepest-out arc (<= s_w) whose k x ring still fits
    for i in range(100, -1, -1):
        s = sw * i / 100
        if fits(s, k * rad(s)): s_in = s; break
    if s_in is not None and s_in < 0.02 * seg: s_in = None  # no room for a wide ring past the base: the base ring alone
    k0 = k  # the base ring (on the host axis) shrunk until it fits too
    while k0 > 1.0 and not fits(0.0, k0 * radii[0]): k0 = max(1.0, k0 - 0.05)
    L = min(h * radii[0], 0.9 * seg - sw)
    new_p, new_r = [], []
    if s_in is not None: new_p.append(p0 + d * s_in); new_r.append(k * rad(s_in))
    if L > 0.05 * h * radii[0]:
        for j in range(1, steps + 1):
            t = j / (steps + 1); s = sw + t * L
            new_p.append(p0 + d * s); new_r.append(rad(s) * (1 + (k - 1) * (1 - t) ** 2))
        new_p.append(p0 + d * (sw + L)); new_r.append(rad(sw + L))
    pts[1:1] = new_p; radii[1:1] = new_r; radii[0] *= k0
    b.bflare_prof = (p0.copy(), d.copy(), u.copy(), e, sw, sw + max(L, 0.0), 2.0 * k * radii[0]) if e != 1.0 else None
    return pts, radii


def flare_stretch(bm, v0, prof):
    """base_flare along (mesh step): every vertex of the limb's tube (from vertex v0) up to where the axis left the host
    (and within rmax of the limb's first-segment axis) is moved out along the host-axis direction a by (e - 1) x its
    offset from the limb axis there, easing (1 - t)^2 to plain at the flare's plain ring; no new geometry, UVs kept."""
    p0, d, a, e, sw, s1, rmax = prof
    bm.verts.ensure_lookup_table()
    for i in range(v0, len(bm.verts)):
        q = bm.verts[i].co - p0; s = q.dot(d)
        if s >= s1 or (q - d * s).length > rmax: continue
        w = 1.0 if s <= sw or s1 <= sw else (1.0 - (s - sw) / (s1 - sw)) ** 2
        bm.verts[i].co += a * (q.dot(a) * (e - 1.0) * w)


def point_at(b, f):
    x = f * (len(b.pts) - 1); i = min(int(x), len(b.pts) - 2); t = x - i
    p = b.pts[i].lerp(b.pts[i + 1], t); r = b.radii[i] + (b.radii[i + 1] - b.radii[i]) * t
    d = (b.pts[i + 1] - b.pts[i]).normalized(); return p, r, d

MERGE_ATTACH = 0.05  # m: a child base within this of its parent's tube surface (or inside it) hangs on that tube
MERGE_SKIPPED = [0]  # merges refused because they would have dropped a stub carrying another child

def axis_gap(p, pts, radii):
    """Distance from p to the tube surface around the polyline pts (radius interpolated per segment); < 0 inside."""
    best = 1e9
    for i in range(len(pts) - 1):
        a, e = pts[i], pts[i + 1] - pts[i]; ll = e.length_squared
        t = 0.0 if ll < 1e-12 else max(0.0, min(1.0, (p - a).dot(e) / ll))
        best = min(best, (p - (a + e * t)).length - (radii[i] + (radii[i + 1] - radii[i]) * t))
    return best

AVOID_STATS = {}  # CFG avoid: per skeleton build, what the clash avoidance changed (STAT avoid)
GOLDEN = math.pi * (3 - math.sqrt(5))  # golden angle, 137.5 deg (levels golden)

def _axis_samples(pts, radii, ds):
    """(point, radius, arc length) every <= ds m along the polyline, both ends included"""
    out, acc = [], 0.0
    for i in range(len(pts) - 1):
        a, e = pts[i], pts[i + 1] - pts[i]; L = e.length; n = max(1, int(math.ceil(L / ds)))
        for k in range(n):
            t = k / n; out.append((a + e * t, radii[i] + (radii[i + 1] - radii[i]) * t, acc + L * t))
        acc += L
    out.append((pts[-1], radii[-1], acc)); return out

def _near_axis(p, pts, radii):
    """(distance to the axis, radius there, arc length there, unit tangent) of the polyline point nearest p"""
    best, acc = None, 0.0
    for i in range(len(pts) - 1):
        a, e = pts[i], pts[i + 1] - pts[i]; ll = e.length_squared; L = math.sqrt(ll)
        t = 0.0 if ll < 1e-12 else max(0.0, min(1.0, (p - a).dot(e) / ll))
        d = (p - (a + e * t)).length
        if best is None or d < best[0]:
            best = (d, radii[i] + (radii[i + 1] - radii[i]) * t, acc + L * t, e / L if L > 1e-9 else UP)
        acc += L
    return best

def fork_zone(c, par):
    """declip's fork zone: the arc length a child tube needs to leave its parent's tube at its own angle"""
    _, rp, _, tan = _near_axis(c.pts[0], par.pts, par.radii)
    cd = (c.pts[1] - c.pts[0]).normalized()
    return (rp + c.radii[0]) / max(cd.cross(tan).length, 0.35) + 0.05

def _bbox(pts, radii):
    r = max(radii)
    return (Vector((min(p.x for p in pts) - r, min(p.y for p in pts) - r, min(p.z for p in pts) - r)),
            Vector((max(p.x for p in pts) + r, max(p.y for p in pts) + r, max(p.z for p in pts) + r)))

def tube_overlap(pts, radii, zc, others, clear, ds=0.25, plate=0.0):
    """CFG avoid: how far the tube (pts, radii) runs into the others, + clear m (sum over its axis samples of the
    capsule overlap). others: (branch, rel, zone): rel "anc" = its parent / an ancestor (its samples within its own fork
    zone zc are its socket), "sib" = rooted on the same parent (skipped where both samples lie within their fork zones:
    the crotch), "stem" = another ground stem (skipped below plate m: the shared root foot), None = must clear."""
    lo, hi = _bbox(pts, radii); tot = 0.0
    obs = []
    for o, rel, zo in others:
        olo, ohi = _bbox(o.pts, o.radii)
        if all(lo[i] - clear <= ohi[i] and olo[i] <= hi[i] + clear for i in range(3)): obs.append((o, rel, zo))
    if not obs: return 0.0
    for p, r, s in _axis_samples(pts, radii, ds):
        for o, rel, zo in obs:
            if rel == "anc" and s <= zc: continue
            if rel == "stem" and p.z < plate: continue
            d, ro, so, _ = _near_axis(p, o.pts, o.radii)
            if rel == "sib" and s <= zc and so <= zo: continue
            g = r + ro + clear - d
            if g > 0: tot += g
    return tot

def avoid_offsets(AV):
    """azimuth offsets (rad) tried in order: 0, +step, -step, +2 step, ... up to max (deg)"""
    st, mx = AV.get("step", 12), AV.get("max", 90)
    out = [0.0]
    for k in range(1, int(mx // st) + 1): out += [math.radians(k * st), -math.radians(k * st)]
    return out

def merge_continuations(branches, M):
    """Sympodial growth: a branch whose last fork sits near its end continues into that child (the best
    aligned one) as one tube. The parent drops its stub past the fork, takes the child's axis, and blends
    its radius into the child's over `blend` points; the child keeps its Br (cards, attach checks, its own
    children) but is not meshed (merged_into). M = dict(at=0.7, ang=65, blend=2, round=0, depth=(0, 99)).
    A best child turning more than `ang` off the parent's end is first swung (with its whole subtree, rigidly,
    about its base) to exactly `ang`, so the limb bends instead of leaving a hairpin with spikes. A merge that would
    drop a stub another child hangs on (that child's bark would float) is skipped: the limb stays as grown."""
    at, ang, nb = M.get("at", 0.7), math.radians(M.get("ang", 65)), M.get("blend", 2)
    dmin, dmax = M.get("depth", (0, 99))  # parent depths allowed to continue (each chain is meshed with its head's sides)
    kids_of = {}  # raw skeleton: child -> parent by nearest axis point (before any merge moves points)
    for c in branches:
        if c.depth == 0 or getattr(c, "prop", False): continue  # K3 props are never continuations
        best = None
        for b in branches:
            if b.depth != c.depth - 1: continue
            k = min(range(len(b.pts)), key=lambda i: (b.pts[i] - c.pts[0]).length)
            d = (b.pts[k] - c.pts[0]).length
            if best is None or d < best[0]: best = (d, b)
        if best: kids_of.setdefault(id(best[1]), []).append(c)
    def subtree(x):
        out, st = [], [x]
        while st:
            y = st.pop(); out.append(y); st += kids_of.get(id(y), [])
        return out
    for b in sorted(branches, key=lambda x: -x.depth):
        if getattr(b, "sides", None) or getattr(b, "keep", False) or len(b.pts) < 2: continue
        if not dmin <= b.depth <= dmax: continue
        seg = [(b.pts[i + 1] - b.pts[i]).length for i in range(len(b.pts) - 1)]
        L = sum(seg); cum = [0.0]
        for x in seg: cum.append(cum[-1] + x)
        kids = []
        for c in branches:
            if c.depth != b.depth + 1 or getattr(c, "merged_into", None) is not None or getattr(c, "sides", None) \
                    or getattr(c, "prop", False): continue
            k = min(range(len(b.pts)), key=lambda i: (b.pts[i] - c.pts[0]).length)
            if (b.pts[k] - c.pts[0]).length < b.radii[k] + 0.1: kids.append((k, c))
        if not kids: continue
        klast = max(k for k, _ in kids)
        if cum[klast] / L < at: continue
        end_d = (b.pts[-1] - b.pts[-2]).normalized()
        cand = [(end_d.angle((c.pts[1] - c.pts[0]).normalized()), k, c) for k, c in kids if k == klast and len(c.pts) > 1]
        if not cand: continue
        pm = [x for x in cand if getattr(x[2], "plane_mid", False)]  # opt-in plane_mid: the stem continues into its
        a, k, c = min(pm or cand, key=lambda x: x[0])  # in-plane middle limb whatever the wave tilts (BanyanGrove v3)
        q = None
        a_lim = ang if b.depth > 0 or M.get("ang0") is None else math.radians(M["ang0"])  # ang0: stems never swing
        if a > a_lim:
            if not M.get("straighten", True): continue
            cd = (c.pts[1] - c.pts[0]).normalized(); axis = end_d.cross(cd)
            if axis.length < 1e-6: continue
            q = Quaternion(axis.normalized(), -(a - ang)); o = c.pts[0].copy()
        k = max(k, 1)  # keep at least the parent's first segment
        ratio = b.radii[k - 1] / max(c.radii[0], 1e-4)
        new_r = b.radii[:k] + [r * (ratio + (1.0 - ratio) * min(1.0, j / max(nb, 1))) for j, r in enumerate(c.radii)]
        cps = c.pts if q is None else [o + q @ (p - o) for p in c.pts]
        if q is not None and c.depth > 0: cps = [Vector((p.x, p.y, max(p.z, 0.25))) for p in cps]
        new_p = b.pts[:k] + cps
        # the merge drops b's stub past the fork: never if another child hangs on that stub (its bark would float;
        # the kid test above only sees children within 0.1 m of a polyline vertex). A child hangs on b when its base
        # is inside b's tube or within MERGE_ATTACH of it; it is left hanging when its base sits farther outside the
        # new tube than before by more than its own base radius (its tube no longer reaches the new parent tube).
        def orphaned(x):
            g0 = axis_gap(x.pts[0], b.pts, b.radii)
            return g0 <= MERGE_ATTACH and axis_gap(x.pts[0], new_p, new_r) > max(g0, 0.0) + x.radii[0]
        if any(x is not c and getattr(x, "merged_into", None) is None and orphaned(x) for x in kids_of.get(id(b), [])):
            MERGE_SKIPPED[0] += 1; continue
        moved = {id(y) for y in subtree(c)} if q is not None else set()  # the swing would move these rigidly
        if any(getattr(x, "prop", False) and not getattr(x, "hang", False) and (getattr(x, "par", None) is b and
               min(range(len(b.pts)), key=lambda i: (b.pts[i] - x.pts[0]).length) >= k
               or id(getattr(x, "par", None)) in moved) for x in branches):
            MERGE_SKIPPED[0] += 1; continue  # a K3 pillar hangs on the stub the merge would drop, or on a swung limb
            # (aerial roots don't block it: they move with their re-seated top)
        if q is not None:
            for y in subtree(c):
                y.pts = [o + q @ (p - o) for p in y.pts]
                if y.depth > 0:
                    for p in y.pts: p.z = max(p.z, 0.25)
        S0 = b.depth == 0 and M.get("ang0") is not None  # stem_cont (ang0)
        # stem_cont: the flute / lobes fade out over the 0.6 m below the stem's last kept ring (no ridge ledge in the
        # elbow), and the joint is corner-cut round0 times (default `round`): a 50-80 deg elbow of a thick stem
        b.lobe_end = cum[k - 1] - (0.6 if S0 else 0.0)
        b.pts = b.pts[:k] + [p.copy() for p in c.pts]
        b.radii = new_r
        rd = M.get("round0", M.get("round", 0)) if S0 else M.get("round", 0)  # corner-cut only the joint (window
        if rd:  # around the fork): a curve, not an elbow
            i0, i1 = max(0, k - 2), min(len(b.pts), k + 3)
            wp, wr = smooth_path(b.pts[i0:i1], b.radii[i0:i1], math.radians(M.get("round_bend", 15)), rd)
            b.pts = b.pts[:i0] + wp + b.pts[i1:]; b.radii = b.radii[:i0] + wr + b.radii[i1:]
            b.lobe_end += 0.0
        RX = M.get("relax")
        if isinstance(RX, (list, tuple)): RX = next((x for x in RX if x.get("depth", (0, 99))[0] <= b.depth <= x.get("depth", (0, 99))[1]), None)
        # opt-in: the sharpest bend around the joint is relaxed toward its neighbours' midpoints (no new rings)
        if RX and len(b.pts) > 4 and RX.get("depth", (0, 99))[0] <= b.depth <= RX.get("depth", (0, 99))[1]:
            kp = RX.get("keep", 1)  # keep=2: the first and last two chain points stay put (the chain's end directions drive the parents' merge swing)
            lo, hi = max(kp, k - 2), min(len(b.pts) - kp, k + 3)
            tn = {j: (b.pts[j] - b.pts[j - 1]).angle(b.pts[j + 1] - b.pts[j]) for j in range(lo, hi)
                  if (b.pts[j] - b.pts[j - 1]).length > 1e-6 and (b.pts[j + 1] - b.pts[j]).length > 1e-6}
            if tn and max(tn.values()) > math.radians(RX.get("min", 12)):
                jm = max(tn, key=tn.get); old_p = [q.copy() for q in b.pts]
                for _ in range(RX.get("iters", 2)):
                    for j in range(max(kp, jm - RX.get("span", 2)), min(len(b.pts) - kp, jm + RX.get("span", 2) + 1)):
                        b.pts[j] = b.pts[j].lerp((b.pts[j - 1] + b.pts[j + 1]) * 0.5, RX.get("w", 0.5))
                # every branch rooted on the chain (b, c and what c already merged) moves rigidly with the chain point nearest
                # its base, so no shoot is left hanging beside the relaxed axis (a thinned tube would need every ring then)
                mem, x = [b, c], getattr(c, "cont", None)
                while x is not None: mem.append(x); x = getattr(x, "cont", None)
                ids = {id(y) for y in mem}; shifted = set()
                for m in mem:
                    for kx in kids_of.get(id(m), []):
                        if id(kx) in ids or id(kx) in shifted or not kx.pts: continue
                        jn = min(range(len(old_p)), key=lambda i: (old_p[i] - kx.pts[0]).length)
                        dv = b.pts[jn] - old_p[jn]
                        if dv.length < 1e-4: continue
                        for y in subtree(kx):
                            if id(y) in shifted: continue
                            shifted.add(id(y)); y.pts = [q + dv for q in y.pts]
                            if y.depth > 0:
                                for q in y.pts: q.z = max(q.z, 0.25)
        b.cont = c; c.merged_into = b
        if S0:  # stem_cont: the chain tapers like the limb and keeps its rings at the bends (keep_rings "bends")
            b.stem_cont = True; b.keep_rings = "bends" if getattr(c, "keep_rings", False) else getattr(b, "keep_rings", False)

def sag_runs(branches, SG):
    """CFG sag (opt-in): every near-level run of a depth-`depth` chain head dips amp x the run length at `at` of it
    (straight down to there and back up: a sag with a mid-span bend; run ends stay). A run: vertices i..j whose chord
    pitches < thr deg and whose heights stay within dev m of the chord (a gently waving limb reads as a beam too),
    >= span m of arc; greedy, longest first from the root. Its merged continuations move point by point; every other
    branch rooted on the chain moves rigidly (with its subtree) by the dip at its root; K3 props are left to the
    re-seat after the merge."""
    thr, span, amp, at = math.radians(SG.get("thr", 10)), SG.get("span", 3.0), SG.get("amp", 0.08), SG.get("at", 0.45)
    dev = SG.get("dev", 0.2)
    kids = {}; dd = SG.get("depth", 1); dd = (dd, dd) if isinstance(dd, int) else dd  # depth: one or (lo, hi)
    for y in branches: kids.setdefault(id(getattr(y, "par", None)), []).append(y)
    for b in branches:
        if not dd[0] <= b.depth <= dd[1] or getattr(b, "merged_into", None) is not None or getattr(b, "prop", False) \
                or len(b.pts) < 3: continue
        old = [p.copy() for p in b.pts]; n = len(old)
        cum = [0.0]
        for i in range(n - 1): cum.append(cum[-1] + (old[i + 1] - old[i]).length)
        def level(i, j):  # chord pitch under thr and every vertex within dev of the chord's height
            dz = old[j].z - old[i].z; hz = Vector((old[j].x - old[i].x, old[j].y - old[i].y)).length
            if math.atan2(abs(dz), max(hz, 1e-9)) >= thr or cum[j] - cum[i] < 1e-6: return False
            return all(abs(old[k].z - old[i].z - dz * (cum[k] - cum[i]) / (cum[j] - cum[i])) < dev for k in range(i, j + 1))
        runs = []; i = 0
        while i < n - 1:
            j = next((j for j in range(n - 1, i, -1) if level(i, j)), None)
            if j is None or cum[j] - cum[i] < span: i += 1; continue
            runs.append((cum[i], cum[j])); i = j
        if not runs: continue
        for c0, c1 in runs:  # the bend needs a ring: a vertex at the dip unless one is within snap x the run of it
            cd = c0 + at * (c1 - c0)
            if min(abs(c - cd) for c in cum) < SG.get("snap", 0.15) * (c1 - c0): continue
            v = max(k for k in range(n - 1) if cum[k] < cd); t = (cd - cum[v]) / max(cum[v + 1] - cum[v], 1e-9)
            old.insert(v + 1, old[v].lerp(old[v + 1], t)); cum.insert(v + 1, cd)
            b.radii.insert(v + 1, b.radii[v] + (b.radii[v + 1] - b.radii[v]) * t); n += 1
        D = [0.0] * n
        for c0, c1 in runs:
            S = c1 - c0
            for v in range(n):
                if c0 - 1e-6 <= cum[v] <= c1 + 1e-6:
                    u = (cum[v] - c0) / S; D[v] = -amp * S * (u / at if u < at else (1.0 - u) / (1.0 - at))
        def disp(q):  # dip at the nearest point of the old axis
            best = None
            for v in range(n - 1):
                a, e = old[v], old[v + 1] - old[v]; ll = e.length_squared
                t = 0.0 if ll < 1e-12 else max(0.0, min(1.0, (q - a).dot(e) / ll))
                dq = (q - (a + e * t)).length
                if best is None or dq < best[0]: best = (dq, D[v] + (D[v + 1] - D[v]) * t)
            return best[1]
        chain = [b]; x = getattr(b, "cont", None)
        while x is not None: chain.append(x); x = getattr(x, "cont", None)
        ids = {id(x) for x in chain}
        tops = [y for x in chain for y in kids.get(id(x), []) if id(y) not in ids and not getattr(y, "prop", False)]
        shift = [(y, disp(y.pts[0])) for y in tops]
        for x in chain[1:]: x.pts = [q + UP * disp(q) for q in x.pts]
        b.pts = [p + UP * D[v] for v, p in enumerate(old)]
        for y, dz in shift:
            st = [y]
            while st:
                z = st.pop(); z.pts = [q + UP * dz for q in z.pts]
                st += [w for w in kids.get(id(z), []) if not getattr(w, "prop", False)]

def stem_layout_points(SL, cnt, seed):
    """CFG stem_layout (opt-in): cnt stem bases scattered over an area with its own random sequence, at least `gap` m
    apart. kind "disc" (r), "ellipse" (rx, ry) or "strip" (w along x, d along y; a hedge/screen row). Sorted by
    distance from the origin, so stem 0 (the full-size one) stands in the middle. Also read by build_skeleton: `rim`
    (m, default 1) = distance at which a stem reaches its full lean, `lean_min` (0.3) = lean share at the centre;
    opt-in `axis_out` (m): stems lean out from the centre segment x in [-axis_out, axis_out] (y = 0) instead of the
    centre point, so a strip fans to both sides along its whole length (no bare middle); off = identical builds.
    opt-in `fixed`=[(x, y, az_deg[, length_m[, lean[, radius share]]]), ...] (build_skeleton): the last len(fixed) stems (the outermost
    bases) stand on these bases instead and lean toward az (that long, and with that lean = tan of the angle off
    vertical, when given), every random draw still taken: e.g. one cane on each long face at each end of a clipped
    hedge section, so the outer sprays of butted sections meet at the joints whatever the seed (Park YHC2 / PHC2
    round 4). A cane that leans out past the `hug` level is pulled back onto it radially, i.e. away from the end
    (0.15 m on the clipped yew, more on a thinner shell): to hold a cane at its x, stand it just inside the level
    with a small lean. Off = identical builds.
    opt-in `stub`=dict(x=<m>, m=<m>) (build_skeleton, make_lod): of every stem whose base stands |x| >= x from the
    centre only the first m metres of bark are meshed (stub_axis; tapered to a tip); its cards stay exactly where
    the whole stem puts them (the attach report still measures them against that axis): the end canes of a hedge
    section are card carriers whose bark would show as the same bare canes at every joint of a run (Park Y-n1).
    Off = identical builds."""
    rng = random.Random(seed * 101 + 7); pts = []; gap = SL.get("gap", 0.12); kind = SL.get("kind", "disc")
    for _ in range(cnt * 400):
        if len(pts) == cnt: break
        if kind == "strip":
            p = Vector((rng.uniform(-0.5, 0.5) * SL["w"], rng.uniform(-0.5, 0.5) * SL["d"], 0.0))
        else:
            a = rng.uniform(0, 2 * math.pi); s = math.sqrt(rng.random())
            rx, ry = (SL["r"], SL["r"]) if kind == "disc" else (SL["rx"], SL["ry"])
            p = Vector((math.cos(a) * s * rx, math.sin(a) * s * ry, 0.0))
        if all((p - q).length >= gap for q in pts): pts.append(p)
    assert len(pts) == cnt, f"stem_layout: only {len(pts)} of {cnt} bases fit at gap {gap}"
    return sorted(pts, key=lambda p: p.length)

def build_skeleton(seed):
    rng = random.Random(seed); out = []; AVOID_STATS.clear()
    cnt, lean, L, r0, r1, gn, spread = CFG["stems"]
    parents = []
    SL = CFG.get("stem_layout")  # opt-in (bamboo groves, screens): stem bases scattered over an area, not on a ring
    if SL: SLP = stem_layout_points(SL, cnt, seed)
    FX = (SL or {}).get("fixed") or []  # opt-in (stem_layout_points): the outermost stems on given bases / headings
    for j, f in enumerate(FX): SLP[cnt - len(FX) + j] = Vector((f[0], f[1], 0.0))
    for k in range(cnt):
        if "lean_dir" in CFG:  # all stems lean one way, fanned around that azimuth
            az = CFG["lean_dir"] + (k - (cnt - 1) / 2) * CFG.get("lean_fan", 0.5) + rng.uniform(-0.15, 0.15)
        else:
            az = 2 * math.pi * k / cnt + rng.uniform(-0.3, 0.3)
            if CFG.get("stem_plane") is not None:  # opt-in: no azimuth jitter (the draw kept): stems evenly round, a
                az = math.radians(CFG["stem_plane"].get("az", 0.0)) + 2 * math.pi * k / cnt  # 2-stem V in one plane
        SPN = Vector((-math.sin(az), math.cos(az), 0.0)) if CFG.get("stem_plane") is not None else None
        le = rng.uniform(*lean) if cnt > 1 else rng.uniform(*lean)
        d = Vector((math.cos(az) * le, math.sin(az) * le, 1.0))
        base = Vector((math.cos(az) * spread, math.sin(az) * spread, 0.0))
        if SL:  # base from the layout; lean outward from the centre (or lean_dir), scaled up toward the rim
            base = SLP[k]; rad = Vector((base.x, base.y, 0.0)); rim = SL.get("rim", 1.0)
            if SL.get("axis_out") is not None:  # opt-in: out from the centre segment, not the centre point
                rad.x -= max(-SL["axis_out"], min(SL["axis_out"], base.x))
            if "lean_dir" not in CFG and rad.length > 1e-3: az = math.atan2(rad.y, rad.x) + (az - 2 * math.pi * k / cnt)
            if k >= cnt - len(FX): az = math.radians(FX[k - (cnt - len(FX))][2])
            le *= SL.get("lean_min", 0.3) + (1.0 - SL.get("lean_min", 0.3)) * min(1.0, rad.length / rim)
            if k >= cnt - len(FX) and len(FX[k - (cnt - len(FX))]) > 4: le = FX[k - (cnt - len(FX))][4]
            d = Vector((math.cos(az) * le, math.sin(az) * le, 1.0))
        sc = 1.0 if k == 0 or cnt < 4 else rng.uniform(0.7, 1.0)
        rs = FX[k - (cnt - len(FX))][5] if SL and k >= cnt - len(FX) and len(FX[k - (cnt - len(FX))]) > 5 else 1.0  # opt-in: a thinner stem (sucker)
        SC = CFG.get("stem_curve")
        if SC:  # opt-in: the stem follows a tilt profile (upright foot, lean, turned-up top), see the CFG notes
            lmid = math.atan(sum(lean) / 2.0)
            parents.append(grow_curve(base, az, math.atan(le) / max(lmid, 1e-3), rng.uniform(*L) * sc, r0 * sc, r1 * sc,
                                      CFG.get("stem_segs", 6), out, gn, seed + k, SC))
        else:
            Ld = rng.uniform(*L) * sc   # (drawn here, as the argument was: the same draw order)
            if SL and k >= cnt - len(FX) and len(FX[k - (cnt - len(FX))]) > 3: Ld = FX[k - (cnt - len(FX))][3]
            def mk_stem(dd):
                tmp = []
                b0 = grow(base, dd, Ld, r0 * sc * rs, r1 * sc * rs, CFG.get("stem_segs", 6), 0, tmp, gn, CFG.get("bend", 0.0),
                          seed + k, up_end=CFG.get("bend_end"), plane=SPN)  # bend_end: stem bend ramps to it (nodding tips)
                return b0, tmp
            sb, tmp = mk_stem(d)
            AV = CFG.get("avoid")
            if AV and AV.get("stems") and k > 0 and sb is not None:
                # opt-in: a stem that shares space with an earlier one above the root plate leans further out (its
                # drawn lean x 1.2, 1.4, ... up to stem_lean max), the first clear one or the least overlap wins
                plate = AV.get("plate", (CFG.get("flare") or {}).get("h", 0.35)); sr = AV.get("stem_r", 1.0)
                others = [(o, "stem", 0.0) for o in parents if o is not None]
                cost = lambda b0: tube_overlap(b0.pts, [x * sr for x in b0.radii], 0.0, others, AV.get("clear", 0.1), plate=plate)
                best = (cost(sb), 1.0, sb, tmp)
                for m in AV.get("stem_lean", (1.2, 1.4, 1.6, 1.8, 2.0)):
                    if best[0] <= 1e-9: break
                    b1, t1 = mk_stem(Vector((d.x * m, d.y * m, 1.0)))
                    if b1 is not None and cost(b1) < best[0] - 1e-9: best = (cost(b1), m, b1, t1)
                if best[1] != 1.0: AVOID_STATS["stems_leaned"] = AVOID_STATS.get("stems_leaned", 0) + 1
                if best[0] > 1e-9: AVOID_STATS["stems_unresolved"] = AVOID_STATS.get("stems_unresolved", 0) + 1
                sb, tmp = best[2], best[3]
            out.extend(tmp); parents.append(sb)
        if SL and SL.get("stub") and abs(base.x) >= SL["stub"]["x"] and parents[-1] is not None:
            parents[-1].stub = SL["stub"]["m"]  # opt-in stem_layout stub: bark meshed that far only
        SP = CFG.get("stem_profile")
        if SP and parents[-1] is not None and not (SP.get("first") and k > 0):  # opt-in: radius x a smoothstep profile over the arc fraction (palm swellings)
            st = parents[-1]
            for f in SP.get("rings", ()):  # opt-in: rings of the profile's own, kept by the ring thinning
                x = [0.0]
                for i in range(len(st.pts) - 1): x.append(x[-1] + (st.pts[i + 1] - st.pts[i]).length)
                c = f * x[-1]; i = max(j for j in range(len(x) - 1) if x[j] <= c); t = (c - x[i]) / max(x[i + 1] - x[i], 1e-9)
                if 1e-3 < t < 0.999: st.pts.insert(i + 1, st.pts[i].lerp(st.pts[i + 1], t)); st.radii.insert(i + 1, st.radii[i] + (st.radii[i + 1] - st.radii[i]) * t)
                st.ring_keep = getattr(st, "ring_keep", []) + [st.pts[i + (t > 1e-3)].copy()]
            seg = [(st.pts[i + 1] - st.pts[i]).length for i in range(len(st.pts) - 1)]
            tot = max(sum(seg), 1e-9); acc = 0.0; ks = sorted(SP["keys"])
            for i in range(len(st.pts)):
                f = acc / tot; acc += seg[i] if i < len(seg) else 0.0
                m = ks[0][1] if f <= ks[0][0] else ks[-1][1]
                for (fa, ma), (fb, mb) in zip(ks, ks[1:]):
                    if fa <= f <= fb:
                        t = (f - fa) / max(fb - fa, 1e-6); t = t * t * (3 - 2 * t); m = ma + (mb - ma) * t; break
                st.radii[i] *= m
    trunk = out[0]; TL = sum((trunk.pts[i + 1] - trunk.pts[i]).length for i in range(len(trunk.pts) - 1))
    PRS = CFG.get("props") or []
    PRS = [PRS] if isinstance(PRS, dict) else list(PRS)
    def prop_tube(st, g, h, r0, r1, PR, j, par, top=None):  # one K3 root: st (buried in par) -> g (under the ground)
        v = g - st; L = v.length; segs = PR.get("segs", 5); arch = PR.get("curve", 0.25) * L
        CO, FO = (PR.get("collar") if top else None), PR.get("foot")
        ts = [i / segs for i in range(segs + 1)]
        if CO or FO:  # extra rings for the collar (swelling into the limb) and the flared foot
            tl = top[1] if top else 0.0  # top: (radius inside the host, axis -> host underside length)
            FW = CO.get("flare") if CO else None  # opt-in flared union: widest ring FW x host r at flare_at x host r
            if FW: tl = CO.get("flare_at", 0.7) * top[1]  # under the axis (the host's skin wraps down into it)
            ex = [tl / L, (tl + CO["h"]) / L] if CO else []
            ex += [(tl + CO["h"] * 0.35) / L] if FW else []  # one more ring: the trumpet curve, not a cone
            ex += [1 - FO["h"] / L] if FO else []
            ts = sorted(set(ts) | {t for t in ex if 0.01 < t < 0.99})
        pts, radii = [], []
        for i, t in enumerate(ts):
            q = st.lerp(g, t)
            q = q + (UP * 0.75 + h * 0.25).normalized() * arch * 4 * t * (1 - t) * (1 - 0.35 * t)  # bowed out and up
            if 0 < i < len(ts) - 1:  # (the collar rings stay on the axis line: they sit in / under the host limb)
                w = min(1.0, t * L / (tl + CO["h"])) if CO else 1.0
                q = q + det_noise_vector(q * 1.7 + Vector((j * 3.1, seed * 0.37, 0.5))) * PR.get("gnarl", 0.0) * L / segs * w
            rad = r0 + (r1 - r0) * t
            if CO:  # swelling: top[0] inside the host, easing (concave) down to the plain radius CO h m under it
                s = t * L; t0 = top[0]
                if FW:  # flare: top[0] on the axis widening to FW x host r at tl, then the same concave ease
                    t0 = FW * top[1]
                    if s <= tl + 1e-6: rad = max(rad, top[0] + (t0 - top[0]) * s / max(tl, 1e-6))
                    elif s < tl + CO["h"]: w = (s - tl) / CO["h"]; rad = max(rad, t0 + (rad - t0) * (1 - (1 - w) ** 2))
                elif s <= tl + 1e-6: rad = max(rad, t0)
                elif s < tl + CO["h"]: w = (s - tl) / CO["h"]; rad = max(rad, t0 + (rad - t0) * (1 - (1 - w) ** 2))
            if FO:  # flared foot: x FO r at the ground ring, easing in over FO h m
                s = (1 - t) * L
                if s < FO["h"]: w = 1 - s / FO["h"]; rad *= 1 + (FO["r"] - 1) * w * w
            pts.append(q); radii.append(rad)
        if PR.get("deep") and "hang" not in PR:  # opt-in: a straight full-girth shaft `deep` m on below the ground ring, so
            pts.append(pts[-1] - UP * PR["deep"]); radii.append(radii[-1])  # a pillar stays in the soil on a slope
        pr = Br(pts, radii, 1); pr.par = par; pr.keep = True; pr.prop = True; out.append(pr); return pr
    for k, PR in enumerate(PRS):  # opt-in K3 stilt / prop roots from the trunk (own random sequence per entry)
        if PR.get("src", "trunk") != "trunk": continue
        prng = random.Random(seed * 41 + 7 + k * 101); az0 = prng.uniform(0, 2 * math.pi); n = PR["n"]
        for j in range(n):
            az = az0 + 2 * math.pi * (j + prng.uniform(-0.3, 0.3)) / n; h = Vector((math.cos(az), math.sin(az), 0.0))
            p, r, d = point_at(trunk, min(1.0, prng.uniform(*PR["z"])))
            g = Vector((p.x, p.y, -PR.get("sink", 0.06))) + h * prng.uniform(*PR["out"])  # where it enters the ground
            r0 = r * PR.get("r", 0.35)
            prop_tube(p + h * r * 0.4, g, h, r0, r0 * PR.get("tip", 0.75), PR, j, trunk)  # base inside the trunk
    def side_limbs(grown):  # extra trunk limbs at absolute heights; grown=True ones get the upper levels' children
        made = []
        for k, S in enumerate(CFG.get("side", ())):
            if bool(S.get("grow")) != grown: continue
            for j in range(S["n"]):
                z = S["z"][0] + (S["z"][1] - S["z"][0]) * (j + rng.uniform(0.1, 0.9)) / S["n"]
                p, r, d = point_at(trunk, min(1.0, z / TL))
                if in_clear(p): continue
                az = rng.uniform(0, 2 * math.pi); perp = Vector((math.cos(az), math.sin(az), 0.0))
                a = math.radians(rng.uniform(*S["ang"])); cd = (d * math.cos(a) + perp * math.sin(a)).normalized()
                rr = r * S["r"]
                c = grow(p - d * min(0.03, r), cd, rng.uniform(*S["len"]), rr, S["tip"] * rr if S["tip"] > 0.05 else S["tip"],
                         4 if grown else 3, 1, out, S.get("gnarl", 0.2), S.get("up", 0.0), seed * 13 + j + k * 17)
                if c: c.par = trunk; made.append(c)
        return made
    for lv, P in enumerate(CFG["levels"]):
        nxt = []
        if lv == 1:
            nxt_extra = side_limbs(True)
            for k, X in enumerate(CFG.get("limbs", ())):  # explicit limbs (e.g. carrying a hanging pod): root -> tip
                root, tip = Vector(X["root"]), Vector(X["tip"]); q, rq, dq = point_at(trunk, min(1.0, root.z / TL))
                st = Vector((q.x, q.y, root.z)); v = tip - st
                c = grow(st, v.normalized(), v.length, X["r"][0], X["r"][1], 6, 1, out, X.get("gnarl", 0.0), 0.0,
                         seed * 17 + k, keep_out=False)
                if c:
                    c.par = trunk; c.radii[-1] = X["r"][1]; c.keep = True  # no taper to a tip: the pod rope is lashed at its end
                    n = len(c.pts) - 1
                    for i in range(1, n):  # gentle upward arch, ends stay put
                        t = i / n; c.pts[i].z += X.get("arch", 0.0) * 4 * t * (1 - t)
                    c.epi = X.get("epiphytes", 0); c.leafy = X.get("leafy")
                    if X.get("children", True): nxt_extra.append(c)
            for k, Sc in enumerate(CFG.get("screens", ())):
                c0 = Vector(Sc["centre"]); w, h, dd = Sc["size"]; az = math.radians(Sc["facing"])
                f = Vector((math.cos(az), math.sin(az), 0.0)); sdir = Vector((-f.y, f.x, 0.0))
                ztop = c0.z + h / 2 + 0.4; q, rq, _ = point_at(trunk, min(1.0, ztop / TL))
                axis = Vector((q.x, q.y, ztop))
                for side in (-1, 1):  # two short limbs from the trunk out over the screen's ends
                    end = c0 + sdir * side * w * 0.45 + Vector((0, 0, h / 2 + 0.3))
                    v = end - axis
                    hl = grow(axis, v.normalized(), v.length, Sc.get("r", 0.16), 0.05, 4, 2, out, 0.05, 0.0,
                              seed * 23 + k * 2 + side, keep_out=False)
                    if not hl: continue
                    hl.par = trunk
                    for j in range(Sc.get("twigs", 7)):  # hanging twigs through the box
                        p0 = point_at(hl, rng.uniform(0.35, 1.0))[0] + f * rng.uniform(-dd / 2, dd / 2) * 0.6
                        tw = grow(p0, (-UP + rand_unit(rng) * 0.15).normalized(), h + 0.2 - (ztop - 0.4 - p0.z) * 0, 0.03,
                                  TIP_R, 3, 3, out, 0.1, 0.0, seed * 29 + j + k * 31, keep_out=False)
                        if tw: tw.screen = k; tw.par = hl
            parents = parents + nxt_extra
        if lv == 0 and CFG.get("fork"):  # decurrent crown: the trunk splits into its major limbs at the top
            F = CFG["fork"]; pt, rt, dt = point_at(trunk, 1.0); az0 = rng.uniform(0, 2 * math.pi)
            for j in range(F["n"]):
                lead = j == 0  # the leader continues the trunk line, so the top never shows a cut end
                f = 1.0 if lead else rng.uniform(0.9, 0.97)  # the other limbs leave a few metres lower, staggered
                p, r, d = point_at(trunk, f)
                az = az0 + 2 * math.pi * j / F["n"] + rng.uniform(-0.35, 0.35)
                perp = Vector((math.cos(az), math.sin(az), 0.0))
                a = math.radians(rng.uniform(4, 12) if lead else rng.uniform(*F["ang"]))
                cd = (d * math.cos(a) + perp * math.sin(a)).normalized()
                rr = rt * (0.85 if lead else F["r"]) if lead else r * F["r"]
                start = pt - dt * rt * 0.6 if lead else p - d * min(0.03, r)
                c = grow(start, cd, rng.uniform(*F["len"]), rr, F["tip"] * rr, 5, 1, out, F.get("gnarl", 0.1),
                         F.get("up", 0.0), seed * 5 + j)
                if c and F.get("collar"): c.collar = F["collar"]  # opt-in: base ring k x wider (levels collar, mesh only)
                if c and F.get("stride"): c.stride = F["stride"]  # opt-in: fork limbs keep every n-th ring in the packed LOD1 (like levels stride)
                if c: c.par = trunk; nxt.append(c)
            trunk.radii[-1] = rt * 0.8  # the leader (0.85 x) sheathes the trunk end
        for b in parents:
            n = P["n"]; wk = P.get("whorl")
            for j in range(n):
                if wk:  # whorls (conifers): wk limbs per height, evenly spread around the parent, staggered per whorl
                    nw = -(-n // wk)
                    if j % wk == 0:
                        w = j // wk
                        fw = P["at"][0] + (P["at"][1] - P["at"][0]) * (w / max(1, nw - 1)) if nw > 1 else P["at"][1]
                        fw = min(1.0, fw + rng.uniform(-0.02, 0.02)); azw = rng.uniform(0, 2 * math.pi)
                        if P.get("golden") is not None:  # opt-in: whorl w turned golden-angle steps from `golden` deg
                            azw = math.radians(P["golden"]) + w * GOLDEN  # (the draw kept), so no sector stays empty
                    f = fw; p, r, d = point_at(b, f)
                    az = azw + 2 * math.pi * (j % wk) / wk + rng.uniform(-0.25, 0.25)
                else:
                    f = P["at"][0] + (P["at"][1] - P["at"][0]) * (j / max(1, n - 1)) if n > 1 else P["at"][1]
                    f = min(1.0, f + rng.uniform(-0.04, 0.04))
                    p, r, d = point_at(b, f)
                    az = rng.uniform(0, 2 * math.pi) if n > 3 else (j / n) * 2 * math.pi + rng.uniform(-0.6, 0.6)
                    if P.get("golden") is not None: az = math.radians(P["golden"]) + j * GOLDEN  # opt-in (draws kept)
                def mk_perp(azx):
                    outw = Vector((p.x, p.y, 0))
                    if wk and P.get("fan") is not None and lv == 0 and outw.length > 0.05:
                        # opt-in fan (multi-stem groves): the whorl opens away from the tree centre, its limbs spread
                        # fan deg around the stem's outward azimuth (the drawn jitter kept), so no limb of a stem
                        # (nor the stem's merged continuation) heads back across the centre over a neighbour stem
                        jit = az - azw - 2 * math.pi * (j % wk) / wk
                        th = (math.atan2(outw.y, outw.x) + math.radians(P["fan"]) * ((j % wk) / max(wk - 1, 1) - 0.5)
                              + jit * P.get("fan_jitter", 1.0) + (azx - az))
                        hz = Vector((math.cos(th), math.sin(th), 0.0)); pp = hz - d * hz.dot(d)
                        return pp.normalized() if pp.length > 1e-6 else d.orthogonal().normalized()
                    pp = d.orthogonal().normalized(); pp.rotate(__import__("mathutils").Quaternion(d, azx))
                    if outw.length > 0.05 and lv == 0 and n <= 3: pp = (pp + outw.normalized() * CFG.get("outward", 1.2)).normalized()
                    return pp
                perp = mk_perp(az)
                # opt-in plane_mid (fan whorls, odd whorl size): the middle limb of each stem's fan, aimed straight out
                # (fan_jitter 0), grows in the stem's own vertical plane (no sideways noise or sway, never swung by
                # avoid) and draws its angle from mid_ang: steeper than the side limbs, so the stem's merged continuation
                # is this limb and stays in that plane (BanyanGrove v3: a V of two stems never crosses on screen)
                MPN = None
                if wk and P.get("plane_mid") and P.get("fan") is not None and lv == 0 and Vector((p.x, p.y, 0)).length > 0.05 \
                        and 2 * (j % wk) == wk - 1:
                    th0 = math.atan2(p.y, p.x); MPN = Vector((-math.sin(th0), math.cos(th0), 0.0))
                if "ang_end" in P:  # angle range moves from `ang` (at[0]) to `ang_end` (at[1]): drooping lower limbs
                    h = max(0.0, min(1.0, (f - P["at"][0]) / max(1e-6, P["at"][1] - P["at"][0])))
                    a = math.radians(rng.uniform(*(x + (y - x) * h for x, y in zip(P["ang"], P["ang_end"]))))
                else:
                    a = math.radians(rng.uniform(*(P["mid_ang"] if MPN is not None and "mid_ang" in P else P["ang"])))
                cd = (d * math.cos(a) + perp * math.sin(a)).normalized()
                ln = rng.uniform(*P["len"]) * CFG.get("len_scale", 1.0)  # olives: long sweeping limbs
                if CFG.get("len_taper"): ln *= 1.0 - CFG["len_taper"] * f  # columnar: shorter limbs higher up
                rf = P["side_r"] if MPN is None and P.get("plane_mid") and "side_r" in P else P["r"]  # opt-in side_r: the side
                rr = min(r * rf, r * 0.9) if P["r"] < 1 else min(0.03, r * 0.6)  # limbs of a plane_mid fan thinner (v3.1)
                if CFG.get("clear") and (in_clear(p) or any(in_clear(p + e * (rr * 1.5 + 0.3)) for e in (UP, -UP, -cd))):
                    continue  # no branch starts in (or with its thickness / buried base cone reaching into) a volume
                def grow_at(off):  # the limb at its drawn azimuth + off (same draws, seed and noise), into a scratch list
                    cdx = cd if off == 0.0 else (d * math.cos(a) + mk_perp(az + off) * math.sin(a)).normalized()
                    tmp = []
                    cx = grow(p - d * min(0.03, r), cdx, ln, rr, P["tip"] * rr if P["tip"] > 0.05 else P["tip"],
                              P.get("segs", 4 if lv == 0 else 3), lv + 1, tmp, P["gnarl"], P["up"], seed * 7 + j + lv * 31,
                              up_end=P.get("up_end"), flat=P.get("flat", 0.0), wave=P.get("wave"), plane=MPN,
                              floor=P.get("floor"))
                    if cx and P.get("root_clear") and r < cx.radii[0] and not P.get("root_out"):  # opt-in: a limb thicker than its host
                        rad = cdx - d * cdx.dot(d)  # (the top whorl on a thin leader) leaves its axis root_clear x its own radius out
                        if rad.length > 1e-6:       # along its own radial, so the whorl's bases don't overlap each other (rigid shift)
                            sh = rad.normalized() * cx.radii[0] * P["root_clear"]; cx.pts = [q + sh for q in cx.pts]
                    if cx and P.get("root_out"):  # opt-in: the whole limb shifted rigidly root_out x parent radius out along
                        rad = cdx - d * cdx.dot(d)  # its own radial (same shape and noise), so a thick limb clears the parent wall sooner
                        if rad.length > 1e-6:
                            sh = rad.normalized() * r * P["root_out"]; cx.pts = [q + sh for q in cx.pts]
                    return cx, tmp
                c, tmp = grow_at(0.0)
                AV = CFG.get("avoid")
                if AV and c is not None and lv + 1 <= AV.get("depth", 1) and MPN is None:
                    # opt-in: a limb whose tube runs into another (not its parent at its socket, not a sibling in the
                    # crotch) is swung round its parent to the first clear azimuth (avoid_offsets), else the least overlap
                    anc, x = set(), b
                    while x is not None: anc.add(id(x)); x = getattr(x, "par", None)
                    others = []
                    for o in out:
                        if getattr(o, "prop", False) or o.depth > AV.get("depth", 1) or len(o.pts) < 2: continue
                        if id(o) in anc: others.append((o, "anc", 0.0))
                        elif getattr(o, "par", None) is b: others.append((o, "sib", fork_zone(o, b)))
                        else: others.append((o, None, 0.0))
                    cost = lambda cx: tube_overlap(cx.pts, cx.radii, fork_zone(cx, b), others, AV.get("clear", 0.1))
                    best = (cost(c), 0.0, c, tmp)
                    for off in avoid_offsets(AV)[1:]:
                        if best[0] <= 1e-9: break
                        c1, t1 = grow_at(off)
                        if c1 is not None and cost(c1) < best[0] - 1e-9: best = (cost(c1), off, c1, t1)
                    if best[1] != 0.0: AVOID_STATS["limbs_turned"] = AVOID_STATS.get("limbs_turned", 0) + 1
                    if best[0] > 1e-9:
                        AVOID_STATS["limbs_unresolved"] = AVOID_STATS.get("limbs_unresolved", 0) + 1
                        AVOID_STATS["limb_overlap"] = round(AVOID_STATS.get("limb_overlap", 0.0) + best[0], 3)
                    c, tmp = best[2], best[3]
                out.extend(tmp)
                if c and P.get("sides"): c.lsides = P["sides"]  # opt-in per-level tube sides (LOD0, LOD1)
                if c and P.get("keep_rings"): c.keep_rings = True  # opt-in: the packed LOD1 meshes every ring (round elbows)
                if c and P.get("base_flare"): c.bflare = P["base_flare"]  # opt-in: a flared socket, meshed only
                if c and P.get("collar"): c.collar = P["collar"]  # opt-in: base ring k x wider + one plain ring (mesh only)
                if c and P.get("stride"): c.stride = P["stride"]  # opt-in: the packed LOD1 keeps every n-th ring
                if c: c.par = b; nxt.append(c)
                if c and MPN is not None: c.plane_mid = True  # merge continues the stem into this limb
        parents = nxt
    side_limbs(False)  # stubs etc.: no children
    for k, PR in enumerate(PRS):  # K3 pillar roots (banyan): from points on depth-`depth` limbs down to the ground
        if PR.get("src") != "limbs": continue
        prng = random.Random(seed * 43 + 11 + k * 101)
        cands = [b for b in out if b.depth == PR.get("depth", 1) and not getattr(b, "prop", False) and len(b.pts) > 1]
        cands.sort(key=lambda b: math.atan2(b.pts[-1].y, b.pts[-1].x))
        if not cands: continue
        host = [cands[int(j * len(cands) / PR["n"]) % len(cands)] for j in range(PR["n"])]  # spread round the crown
        for j in range(PR["n"]):
            b = host[j]; slot = host[:j].count(b); cnt = host.count(b); a0, a1 = PR["at"]
            p, r, d = point_at(b, a0 + (a1 - a0) * (slot + prng.uniform(0.15, 0.85)) / cnt)  # pillars on one limb spaced
            if p.z < PR.get("minz", 1.5): continue
            h = Vector((p.x, p.y, 0.0)); h = h.normalized() if h.length > 1e-6 else Vector((1, 0, 0))
            g = Vector((p.x, p.y, -PR.get("sink", 0.06))) + h * prng.uniform(*PR.get("drift", (0.0, 0.3)))
            r0 = max(TIP_R * 2, r * PR.get("r", 0.6))
            if not any(x in PR for x in ("rv", "lean", "hang", "fuse", "collar", "foot")):  # the original pillar
                prop_tube(p - UP * r * 0.4, g, h, r0, r0 * PR.get("tip", 1.2), dict(PR, curve=PR.get("curve", 0.0)), j, b).pillar = True
                continue
            # opt-in extras: rv radius range (x r), lean (deg, random azimuth), hang=(lo, hi) m: an aerial root hanging
            # that far and ending in the air (>= floor m up), fuse=(p2, p3): a fused pair / triple (members side by side
            # along the limb, gap x limb radius apart there, splayed fuse_spread x their ground radius at the foot),
            # collar=dict(r, h): top swelling (r x limb radius, <= 0.62) easing into the pillar over h m, foot=dict(r, h)
            r0 = max(TIP_R * 2, r0 * prng.uniform(*PR.get("rv", (1.0, 1.0))))
            if "lean" in PR:
                az = prng.uniform(0, 2 * math.pi); ln = math.tan(math.radians(prng.uniform(*PR["lean"]))) * p.z
                g = g + Vector((math.cos(az), math.sin(az), 0.0)) * ln
            if "hang" in PR:
                g = Vector((g.x, g.y, max(PR.get("floor", 1.2), p.z - prng.uniform(*PR["hang"]))))
            u = prng.random(); p2, p3 = PR.get("fuse", (0.0, 0.0))
            m = 3 if u < p3 else 2 if u < p3 + p2 else 1
            dl = Vector((d.x, d.y, 0.0)); dl = dl.normalized() if dl.length > 1e-6 else Vector((1, 0, 0))
            sd = Vector((-dl.y, dl.x, 0.0)); CO = PR.get("collar")
            mem = []   # the group's members first (same draws, same order), then placed and meshed
            for e in range(m):
                o = (e + 1) // 2 * (1 if e % 2 else -1)  # 0, +1, -1 along the limb
                re = r0 if e == 0 else r0 * prng.uniform(0.5, 0.85)
                ge = g + dl * (o * r * PR.get("gap", 0.9)) + (sd * (re * PR.get("fuse_spread", 1.8) * prng.uniform(0.7, 1.2)
                                                                 * (1 if prng.random() < 0.5 else -1)) if e else Vector())
                rt = r0 * PR.get("tip", 1.2) if e == 0 else re * PR.get("tip", 1.2)
                mem.append((e, o, re, ge, rt))
            AV = CFG.get("avoid")
            if AV and AV.get("props", True):
                # opt-in: the group (pillars or an aerial-root curtain) must stand clear of every other tube (stems,
                # limbs, shoots: not its host limb) and of the pillars / roots already placed: else it slides along its
                # limb to the nearest clear spot within `at` (above minz), else it is dropped
                pc = AV.get("prop_clear", 0.1)
                obst = [(x, None, 0.0) for x in out if x is not b and len(x.pts) > 1 and getattr(x, "prop", False) is False
                        and x.depth <= AV.get("prop_depth", 2)] + [(x, None, 0.0) for x in out if getattr(x, "prop", False)]
                pj = _near_axis(p, b.pts, b.radii)[2] / max(sum((b.pts[i + 1] - b.pts[i]).length for i in range(len(b.pts) - 1)), 1e-9)
                def gcost(pq, rq):
                    dv = pq - p; tot = 0.0
                    for e, o, re, ge, rt in mem:
                        st = pq + dl * (o * rq * PR.get("gap", 0.9))
                        gq = ge + Vector((dv.x, dv.y, dv.z if "hang" in PR else 0.0))
                        tot += tube_overlap([st - UP * rq, gq], [max(re, rt), max(re, rt)], 0.0, obst, pc)
                    return tot
                best = (gcost(p, r), p, r)
                if best[0] > 1e-9:
                    s0, s1 = PR.get("slide", (a0, a1))  # slide range along the limb (default: the group's `at`)
                    fs = sorted((s0 + (s1 - s0) * i / 24 for i in range(25)), key=lambda x: abs(x - pj))
                    for fq in fs[1:]:
                        pq, rq, _ = point_at(b, fq)
                        if pq.z < PR.get("minz", 1.5): continue
                        v = gcost(pq, rq)
                        if v < best[0] - 1e-9: best = (v, pq, rq)
                        if v <= 1e-9: break
                kind = "roots" if "hang" in PR else "pillars"
                if best[0] > 1e-9:
                    AVOID_STATS[kind + "_dropped"] = AVOID_STATS.get(kind + "_dropped", 0) + 1; continue
                if best[1] is not p:
                    AVOID_STATS[kind + "_moved"] = AVOID_STATS.get(kind + "_moved", 0) + 1
                    dv = best[1] - p; p, r = best[1], best[2]
                    mem = [(e, o, re, ge + Vector((dv.x, dv.y, dv.z if "hang" in PR else 0.0)), rt) for e, o, re, ge, rt in mem]
            for e, o, re, ge, rt in mem:
                st = p + dl * (o * r * PR.get("gap", 0.9))
                if CO:  # top on the limb axis, swelling to CO r x the limb radius inside it
                    rm = min(re, 0.5 * r); tr = min(0.62 * r, max(rm, CO["r"] * r))
                    x = prop_tube(st, ge, h, rm, rt, dict(PR, curve=PR.get("curve", 0.0)), j * 3 + e, b, top=(tr, r))
                    FW = CO.get("flare"); x.seat = (0.0, (CO.get("flare_at", 0.7) * r if FW else r) + CO["h"]); x.bury = 0.3
                    x.rigid = (CO.get("flare_at", 0.7) * r + 0.35 * CO["h"]) if FW else 0.0  # late seat: collar kept whole
                    x.keep_rings = bool(FW)  # flared union: the packed LOD1 keeps every collar ring (no faceted cap)
                else:
                    x = prop_tube(st - UP * r * 0.4, ge, h, re, rt, dict(PR, curve=PR.get("curve", 0.0)), j * 3 + e, b)
                x.pillar = True; x.hang = "hang" in PR
                if x.hang and PR.get("hard"): x.floor = PR.get("floor", 1.2)  # opt-in: the floor holds after slides / seats
                if PR.get("sides"): x.sides = PR["sides"]
    L = CFG.get("lianas")
    if L:  # thin climbing vine stems hugging the trunk, winding slowly up; stop before any keep-out volume
        for j in range(L["n"]):
            az0 = 2 * math.pi * j / L["n"] + rng.uniform(-0.4, 0.4); tw = rng.uniform(-1, 1) * L.get("twist", 0.6)
            z1 = rng.uniform(*L["z"]); lr = rng.uniform(*L["r"]); pts, radii = [], []
            for i in range(L.get("segs", 12) + 1):
                t = i / L.get("segs", 12); z = z1 * t
                q, r, _ = point_at(trunk, min(1.0, z / TL)); az = az0 + tw * t * 2 * math.pi
                pt = Vector((q.x, q.y, z)) + Vector((math.cos(az), math.sin(az), 0.0)) * (r * 0.97 + lr)
                if CFG.get("clear") and in_clear(pt): break
                pts.append(pt); radii.append(lr)
            if len(pts) >= 3:
                radii[-1] = TIP_R; lb = Br(pts, radii, 1); lb.sides = 3; out.append(lb)
    B = CFG.get("buttress")
    if B:  # flaring roots: from the trunk at height z out and down to the waterline at reach
        for j in range(B["n"]):
            az = 2 * math.pi * j / B["n"] + rng.uniform(-0.25, 0.25)
            z = rng.uniform(*B["z"]); p, r, _ = point_at(trunk, min(1.0, z / TL))
            out_d = Vector((math.cos(az), math.sin(az), 0.0)); R = rng.uniform(*B["reach"])
            pts = [p + out_d * r * 0.2]; radii = [B["r"]]
            for i in range(1, 5):  # concave sweep: steep near the trunk, flat into the water
                t = i / 4; pts.append(Vector((p.x, p.y, 0)) + out_d * (r * 0.6 + R * t ** 0.8) + Vector((0, 0, z * (1 - t) ** 2.2)))
                radii.append(B["r"] * (1 - 0.75 * t))
            if B.get("tip") is not None or B.get("dive"):  # opt-in (header): thicker root ends / ends diving under the ground
                kt = 0.25 if B.get("tip") is None else B["tip"]
                for i in range(1, 5):
                    t = i / 4; radii[i] = B["r"] * (1 - (1 - kt) * t); pts[i] = pts[i] - Vector((0, 0, B.get("dive", 0.0) * t ** 3))
            out.append(Br(pts, radii, 1))
    K = CFG.get("knees")
    if K:  # opt-in K-K cypress knees (header): own sequence, appended last so nothing else moves
        kr = random.Random(seed * 131 + 17); c0 = trunk.pts[0]
        for j in range(kr.randint(*K["n"])):
            az = kr.uniform(0, 2 * math.pi); r1, r2 = K["r"]; R = math.sqrt(kr.uniform(r1 * r1, r2 * r2))
            h = kr.uniform(*K["h"]); r0 = kr.uniform(*K["r0"]); ln = K.get("lean", 0.15)
            d = Vector((kr.uniform(-ln, ln), kr.uniform(-ln, ln), 1.0)).normalized()
            b0 = Vector((c0.x + math.cos(az) * R, c0.y + math.sin(az) * R, -0.08))
            kb = Br([b0, b0 + d * (0.08 + h * 0.5), b0 + d * (0.08 + h)], [r0, r0 * 0.75, r0 * 0.4], 0)
            kb.sides = K.get("sides", 4); kb.knee = True; out.append(kb)
    if CFG.get("yaw"):  # opt-in: the whole skeleton turned about z (deg; no draws): faces a placed tree's set camera
        Rz = __import__("mathutils").Matrix.Rotation(math.radians(CFG["yaw"]), 3, 'Z')
        for b in out: b.pts = [Rz @ q for q in b.pts]
    return out

# --------------------------------------------------------------------------- meshing
TIP_R = 0.003  # radius of a tapered branch end (m)

def flare_axis(br):
    """CFG flare=dict(r=1.3, h=0.35, skirt=0.05, steps=2): the ground ring of a ground-rooted stem (depth 0, base at
    z=0) widens to r x its radius, easing back (quadratic, concave) to the plain radius h m up the axis (h at most 30 %
    of the stem's length, so short bush stems are not flared end to end), with rings added at h*j/steps
    (j = 1..steps) unless a skeleton point sits within 2 cm; one closed skirt ring sits `skirt` m below z=0.
    Mesh only: the skeleton (cards, attach, merges) is unchanged. Returns (pts, radii, skirt depth or None, h)."""
    F = CFG.get("flare")
    if not F or br.depth != 0 or br.pts[0].z > 0.05 or len(br.pts) < 2 or getattr(br, "knee", False) or \
            getattr(br, "noflare", False):  # far level flare=False (opt-in): no flare, no skirt
        return br.pts, br.radii, None, 0.0
    fr, sk, n = F.get("r", 1.3), F.get("skirt", 0.05), F.get("steps", 2)
    h = min(F.get("h", 0.35), 0.3 * sum((br.pts[i + 1] - br.pts[i]).length for i in range(len(br.pts) - 1)))
    ease = lambda s: 1.0 + (fr - 1.0) * max(0.0, 1.0 - s / h) ** 2
    pts, radii = [br.pts[0].copy()], [br.radii[0] * fr]; acc = 0.0
    for i in range(1, len(br.pts)):
        a, b = br.pts[i - 1], br.pts[i]; L = (b - a).length
        for j in range(1, n + 1):
            s = h * j / n
            if acc + 0.02 < s < acc + L - 0.02:
                t = (s - acc) / L
                pts.append(a.lerp(b, t)); radii.append((br.radii[i - 1] + (br.radii[i] - br.radii[i - 1]) * t) * ease(s))
        acc += L
        pts.append(b.copy()); radii.append(br.radii[i] * ease(acc))
    sp = pts[0] - Vector((0, 0, sk))
    sa = F.get("skirt_axis")
    if sa:  # opt-in: skirt on the stem axis (offset / ship scale: the pack keeps underground depths, scales x/y)
        d0 = br.pts[1] - br.pts[0]
        if d0.z > 1e-4: sp = pts[0] - Vector((d0.x / d0.z * sk / sa, d0.y / d0.z * sk / sa, sk))
    return [sp] + pts, [radii[0]] + radii, sk, h

def tube(bm, br, sides, lobe_amt, cap, phase=0.0, far=False):  # phase: ring start angle (far levels: `phase`, so two LODs in one file share no ring edges)
    rings = []; acc = 0.0; prev_n = None
    pts, radii, skirt, fh = flare_axis(br)
    ST = CFG.get("stem_tip") if br.depth == 0 else None  # opt-in (header): stem end ring narrowed, low end cap
    if ST: radii = list(radii[:-1]) + [radii[-1] * ST.get("r", 1.0)]
    SD = CFG.get("stem_dome") if br.depth == 0 and not getattr(br, "stem_cont", False) else None
    if isinstance(SD, dict) and SD.get("shoulder") and len(pts) > 1:  # opt-in: a rounded shoulder ring under the dome
        hk, rk = SD["shoulder"]; te = (pts[-1] - pts[-2]).normalized()
        pts = pts + [pts[-1] + te * radii[-1] * SD["k"] * hk]; radii = radii + [radii[-1] * rk]
    for i, (p, r) in enumerate(zip(pts, radii)):
        t = (pts[i + 1] - p).normalized() if i < len(pts) - 1 else (p - pts[i - 1]).normalized()
        if i > 0: acc += (p - pts[i - 1]).length
        if skirt is not None:  # flare rings tilt from horizontal at the ground (no flattened ellipse, no squashed
            s0 = (pts[1] - pts[0]).length if CFG["flare"].get("skirt_axis") else skirt  # skirt_axis: slanted skirt length
            w = min(1.0, max(0.0, (acc - s0) / max(fh, 1e-3)))  # quads on a leaning stem) to the axis direction at h
            t = (UP * (1.0 - w) + t * w).normalized()
        if prev_n is None:
            n = UP.cross(t)
            if n.length < 1e-4: n = Vector((1, 0, 0)).cross(t)
            n.normalize()
        else:
            n = (prev_n - t * prev_n.dot(t)).normalized()
        prev_n = n; b = t.cross(n); ring = []
        lb = lobe_amt if br.depth == 0 else 0.0; fade = 1.0
        if CFG.get("merge") or CFG.get("smooth"):  # extra rings: phase by arc length, fade along a merged limb
            ph = 1.7 * acc / 0.45
            le = getattr(br, "lobe_end", None)
            if le is not None and acc > le: fade = max(0.0, 1.0 - (acc - le) / 0.6)
            lb *= fade
        else:
            ph = 1.7 * i
        FL = CFG.get("flute") if br.depth == 0 and not getattr(br, "knee", False) else None
        if FL:  # opt-in: fluted stem of fused root strands: alternate ring vertices ridge / groove (sides = 2 x n
            # strands), each strand its own size, ridges deeper toward the base (buttresses), the ring turned by twist
            # rad/m with height so the strands spiral
            amp = FL["amt"] * fade * (1.0 + FL.get("base", 0.0) * max(0.0, 1.0 - acc / FL.get("base_h", 1.5)))
            even = None
            nr = max(3, CFG.get("sides", (7, 5, 4))[0] // 2)
            if far and sides < 2 * nr and FL.get("far", "even") == "even":  # too few sides for the flutes (header): the ring as wide on average as the nr-gon of LOD0's ridges
                sm = sum(1.0 + FL.get("vary", 0.4) * (((k * 0.618034 + 0.31) % 1.0) * 2 - 1) for k in range(nr)) / nr
                even = (1.0 + amp * sm) * (nr * math.sin(math.pi / nr)) / (sides * math.sin(math.pi / sides))
        for s in range(sides):
            if FL:
                a = 2 * math.pi * s / sides + FL.get("twist", 0.0) * acc
                k = s // 2; sz = 1.0 + FL.get("vary", 0.4) * (((k * 0.618034 + 0.31) % 1.0) * 2 - 1)
                lobe = even if even is not None else 1.0 + amp * (sz if s % 2 == 0 else -1.0)
            else:
                a = 2 * math.pi * s / sides + phase
                lobe = 1.0 + lb * math.sin(3 * a + ph)
            q = p + (n * math.cos(a) + b * math.sin(a)) * r * lobe
            if br.depth == 0 and i == (1 if skirt is not None else 0): q.z = 0.0
            elif i == 0 and skirt is not None: q.z = -skirt
            ring.append(bm.verts.new(q))
        rings.append((ring, acc))
    for (r0, v0), (r1, v1) in zip(rings, rings[1:]):
        for s in range(sides):
            s2 = (s + 1) % sides
            f = bm.faces.new((r0[s], r0[s2], r1[s2], r1[s])); f.material_index = 0
    if skirt is not None:  # flat disc closing the skirt ring below ground: no open bottom edge
        ring = rings[0][0]; c = bm.verts.new(Vector((pts[0].x, pts[0].y, -skirt)))
        for s in range(sides):
            f = bm.faces.new((ring[(s + 1) % sides], ring[s], c)); f.material_index = 0
    rosette = CFG["crown"]["mode"] == "rosette"  # palm suckers (side limbs, no taper) need the buried base cone too
    if br.depth > 0 and (CFG.get("taper") or rosette):  # base ring closed by a cone buried in the parent: no open fork ring
        ring = rings[0][0]
        t = (br.pts[1] - br.pts[0]).normalized()
        # opt-in `bury` (default 1.5): apex depth behind the base ring x its radius. A thick limb on a thin lobed trunk
        # pokes the default cone out of the trunk's far side (a strap / faceted wedge); 0.25 keeps it inside the trunk
        q = br.pts[0] - t * max(br.radii[0] * (getattr(br, "bury", None) or CFG.get("bury", 1.5)), 0.02)
        if q.z < 0.0: q.z = 0.0  # a low sucker's buried cone stays above ground (it sits in the flared trunk base)
        apex = bm.verts.new(q)
        for s in range(sides):
            f = bm.faces.new((ring[(s + 1) % sides], ring[s], apex)); f.material_index = 0
    if cap:  # pointed cone closes the branch end (no open ring / flat disc)
        ring = rings[-1][0]
        t = getattr(br, "cap_d", None) or (br.pts[-1] - br.pts[-2]).normalized()
        # forked trunk: a low crotch dome, not a spear; palm stem / sucker under a rosette: a blunt cone in the frond bases
        SD = CFG.get("stem_dome") if not getattr(br, "stem_cont", False) else None  # stem_cont: a limb's spear tip
        k = 0.35 if (br.depth == 0 and CFG.get("fork")) else (SD["k"] if isinstance(SD, dict) else SD) \
            if (br.depth == 0 and SD) else 1.0 if rosette else 2.5
        BL = CFG.get("blunt")  # opt-in blunt ends: a low dome (cap x the end radius), not a 2 cm spear
        apex = bm.verts.new(br.pts[-1] + t * (br.cap_h if getattr(br, "cap_h", None) else max(br.radii[-1] * BL.get("cap", 0.6), 0.004) if BL and br.depth > 0
                                              else ST["cap"] if ST and ST.get("cap") is not None
                                              else max(br.radii[-1] * k, 0.02)))
        for s in range(sides):
            f = bm.faces.new((ring[s], ring[(s + 1) % sides], apex)); f.material_index = 0
        return apex

def card(bm, uvl, base, d, nrm, s, fold, cell=None):
    """cell (atlas cell dict from <tex>_Leaves_Cards.json): UVs span that cell instead of the whole texture; the card
    width follows the cell's width/height (square atlas: UV ratio = pixel ratio; square cells = square cards)."""
    u0, v0, u1, v1 = cell["rect"] if cell else (0.0, 0.0, 1.0, 1.0)
    d = d.normalized(); nrm = (nrm - d * nrm.dot(d)).normalized(); side = nrm.cross(d)
    w = side * s * 0.5 * (u1 - u0) / (v1 - v0); base = base - d * s * 0.05; top = base + d * s; fv = nrm * s * fold
    if fold > 0:
        vs = [bm.verts.new(x) for x in (base - w, base + fv, base + w, top + w, top + fv, top - w)]
        for idx, us in (((0, 1, 4, 5), (0, .5, .5, 0)), ((1, 2, 3, 4), (.5, 1, 1, .5))):
            f = bm.faces.new([vs[k] for k in idx]); f.material_index = 1
            for loop, u, v in zip(f.loops, us, (0, 0, 1, 1)): loop[uvl].uv = (u0 + u * (u1 - u0), v0 + v * (v1 - v0))
    else:
        vs = [bm.verts.new(x) for x in (base - w, base + w, top + w, top - w)]
        f = bm.faces.new(vs); f.material_index = 1
        for loop, (u, v) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): loop[uvl].uv = (u0 + u * (u1 - u0), v0 + v * (v1 - v0))

def sprig_card(bm, uvl, A, d, roll, s, fold, cell, dry=False, mirror=False):
    """Card whose atlas stem-base attach point lands exactly on A (a point on a branch axis); s = card length,
    width = s x the cell's width/height (square cells: square cards).
    dry: only return its corner points (0,0), (1,0), (1,1), (0,1), nothing is created.
    mirror: the cell is shown U-mirrored (same winding); the mirrored attach point still lands on A."""
    d = d.normalized(); n = (roll - d * roll.dot(d)).normalized(); side = n.cross(d)
    u0, v0, u1, v1 = cell["rect"]
    au = (cell["attach"][0] - u0) / (u1 - u0); av = (cell["attach"][1] - v0) / (v1 - v0)
    if mirror: au = 1.0 - au
    sw = s * (u1 - u0) / (v1 - v0)
    fv = n * s * fold
    O = A - (side * (au - 0.5) * sw + d * av * s + fv * max(0.0, 1.0 - abs(au - 0.5) * 2))
    grid = ((0, 0), (.5, 0), (1, 0), (1, 1), (.5, 1), (0, 1)) if fold > 0 else ((0, 0), (1, 0), (1, 1), (0, 1))
    if dry: return [O + side * (lu - 0.5) * sw + d * lv * s for lu, lv in ((0, 0), (1, 0), (1, 1), (0, 1))]
    first = len(bm.verts)
    vs = [bm.verts.new(O + side * (lu - 0.5) * sw + d * lv * s + (fv if lu == 0.5 else Vector())) for lu, lv in grid]
    quads = ((0, 1, 4, 5), (1, 2, 3, 4)) if fold > 0 else ((0, 1, 2, 3),)
    for q in quads:
        f = bm.faces.new([vs[k] for k in q]); f.material_index = 1
        for loop, k in zip(f.loops, q):
            lu, lv = grid[k]; loop[uvl].uv = (u0 + ((1.0 - lu) if mirror else lu) * (u1 - u0), v0 + lv * (v1 - v0))
    return first, grid, (au, av)

def card_attach_point(P, grid, au, av):
    """Atlas attach point of a built card: P maps its grid (lu, lv) keys to vertex positions."""
    bot = P[(0, 0)].lerp(P[(1, 0)], au); top = P[(0, 1)].lerp(P[(1, 1)], au)
    if (.5, 0) in P:  # folded card: piecewise through the mid column
        bot = P[(0, 0)].lerp(P[(.5, 0)], au * 2) if au < .5 else P[(.5, 0)].lerp(P[(1, 0)], au * 2 - 1)
        top = P[(0, 1)].lerp(P[(.5, 1)], au * 2) if au < .5 else P[(.5, 1)].lerp(P[(1, 1)], au * 2 - 1)
    return bot.lerp(top, av)

def nearest_on_axis(A, pts, radii):
    """(distance, point, radius) of the nearest point to A on the polyline pts (radius interpolated per segment)."""
    best = (1e9, pts[0], radii[0])
    for i in range(len(pts) - 1):
        p0, seg = pts[i], pts[i + 1] - pts[i]
        t = max(0.0, min(1.0, (A - p0).dot(seg) / max(seg.length_squared, 1e-12)))
        q = p0 + seg * t; dd = (A - q).length
        if dd < best[0]: best = (dd, q, radii[i] + (radii[i + 1] - radii[i]) * t)
    return best

def snap_cards_to_bark(bm, branches, cards, meshed):
    """The bark is meshed on other axes than the ones the cards were rooted on: LOD1 (lod1_subset) keeps every other
    ring, so a card rooted between kept rings hangs off the chord (WeepingWillow 10 % of cards, cedars 3.5 %, 5-46 cm);
    a merged child's cards sit on the child's axis, not on the smoothed head tube that meshes it (a few cm). Each card
    whose attach point lies farther than the tube radius from the meshed axis of the tube carrying its branch (the head
    of its merge chain) is moved rigidly so the point sits on that axis; cards within the radius never move. meshed:
    skeleton index -> (pts, radii) actually meshed. Returns the shifts (m) of the moved cards."""
    idx = {id(b): i for i, b in enumerate(branches)}
    bm.verts.ensure_lookup_table()
    order = sorted(cards, key=lambda c: c[0]); ends = [c[0] for c in order[1:]] + [len(bm.verts)]
    moved = []
    for (first, grid, (au, av), b, _), end in zip(order, ends):
        h = b
        while getattr(h, "merged_into", None) is not None: h = h.merged_into
        if idx[id(h)] not in meshed: continue
        A = card_attach_point({g: bm.verts[first + k].co for k, g in enumerate(grid)}, grid, au, av)
        dd, Q, r = nearest_on_axis(A, *meshed[idx[id(h)]])
        if dd <= max(r, 1e-4): continue
        sh = Q - A
        for k in range(first, end): bm.verts[k].co += sh
        moved.append(dd)
    return moved

UNSTACK_ROLLS = []  # (normal, axis, roll rad) of the cards the LOD1 roll pass turned: the far levels replay them (twin cards)

def roll_cards(bm, cards, DC, tilt, ground, record=None, replay=None):
    """crown unstack (header): roll cards about their own axis through the attach point so that no two cards are
    coincident (z-fight) and no card sits in a large parallel stack. Returns a stats dict.
    record: list that gets (pre-roll normal, axis, net roll rad) per turned card; replay: such a list, applied instead of the
    search (a far LOD level draws the LOD1 cards grown about their attach points; its cards must stay twins of the shipped
    LOD1 cards, same axis and normal within ~1 deg, so it turns each card by the LOD1 roll of the card with that normal+axis)."""
    import numpy as np
    deg, mm = DC.get("deg", 6.0), DC.get("mm", 8.0) / 1000.0
    cosd = math.cos(math.radians(deg)); K = DC.get("samples", 11)
    sdeg, soff, srad, smax = DC.get("stack_deg", 15.0), DC.get("stack_off", 0.10), DC.get("stack_rad", 0.5), DC.get("stack_max", 0.6)
    coss = math.cos(math.radians(sdeg))
    lo, hi = tilt if tilt else (10.0, 90.0)
    bm.verts.ensure_lookup_table()
    cl = [c for c in cards if len(c[1]) == 4]  # unfolded cards only
    n = len(cl)
    if n < 2: return dict(cards=n)
    V = np.array([[list(bm.verts[c[0] + k].co) for k in range(4)] for c in cl])  # (n, 4, 3): corners (0,0) (1,0) (1,1) (0,1)
    ATT = np.array([list(card_attach_point({g: bm.verts[c[0] + k].co for k, g in enumerate(c[1])}, c[1], *c[2])) for c in cl])
    g = np.linspace(0.0, 1.0, K); GU, GV = np.meshgrid(g, g); GU = GU.ravel(); GV = GV.ravel()
    def frame(Vc):  # origin, e1, e2, unit normal, centre, radius, area
        o = Vc[0]; e1 = Vc[1] - Vc[0]; e2 = Vc[3] - Vc[0]; nn = np.cross(e1, e2); a = np.linalg.norm(nn)
        return o, e1, e2, nn / a, (Vc[0] + Vc[2]) * 0.5, 0.5 * np.linalg.norm(Vc[2] - Vc[0]), a
    FR = [frame(V[i]) for i in range(n)]
    O = np.array([f[0] for f in FR]); E1 = np.array([f[1] for f in FR]); E2 = np.array([f[2] for f in FR])
    N = np.array([f[3] for f in FR]); Cc = np.array([f[4] for f in FR]); R = np.array([f[5] for f in FR]); Ar = np.array([f[6] for f in FR])
    AX = E2 / np.linalg.norm(E2, axis=1)[:, None]  # card axis (base to tip)
    D = np.linalg.norm(Cc[:, None] - Cc[None], axis=2)
    near = [np.where((D[i] < R[i] + R + 1e-9) & (np.arange(n) != i))[0] for i in range(n)]  # footprint neighbours
    snear = [np.where((D[i] < srad) & (np.arange(n) != i))[0] for i in range(n)]
    def samples(o, e1, e2): return o + GU[:, None] * e1 + GV[:, None] * e2
    def hits(o1, e11, e12, n1, j, o2=None):
        """number of sample points of card (o1,e11,e12) within mm of card j's plane and inside j's quad, and the reverse"""
        oj, e1j, e2j, nj = O[j], E1[j], E2[j], N[j]
        if abs(float(n1 @ nj)) < cosd: return 0
        c = 0
        for (oa, ea, eb, ob, fa, fb, nb) in ((o1, e11, e12, oj, e1j, e2j, nj), (oj, e1j, e2j, o1, e11, e12, n1)):
            S = samples(oa, ea, eb) - ob
            dist = S @ nb; u = (S @ fa) / (fa @ fa); v = (S @ fb) / (fb @ fb)
            c += int(((np.abs(dist) < mm) & (u > -0.02) & (u < 1.02) & (v > -0.02) & (v < 1.02)).any())
        return c
    def conflicts(i, o, e1, e2, nn):
        return sum(1 for j in near[i] if hits(o, e1, e2, nn, j))
    def stack(i, nn, cen):
        j = snear[i]
        if not len(j): return Ar[i]
        par = np.abs(N[j] @ nn) > coss; off = np.abs((Cc[j] - cen) @ nn) < soff
        return Ar[i] + float((Ar[j] * (par & off)).sum())
    zlim = [min(float(V[i][:, 2].min()), ground) for i in range(n)]
    def candidates(i):
        d = AX[i]; u = np.array([0.0, 0.0, 1.0]) - d * d[2]
        if np.linalg.norm(u) < 1e-3: return []
        u /= np.linalg.norm(u); w = np.cross(d, u)
        a0 = math.degrees(math.atan2(float(N[i] @ w), float(N[i] @ u)))
        out = []
        for sgn in (1.0, -1.0):
            for a in np.arange(lo, hi + 1e-6, 4.0):
                out.append(sgn * a)
        # nearest roll first; a0 itself excluded
        out = sorted(set(round(x, 3) for x in out), key=lambda x: abs(((x - a0 + 180.0) % 360.0) - 180.0))
        return [(x, u, w, d) for x in out if abs(((x - a0 + 180.0) % 360.0) - 180.0) > 1.0]
    def rolled(i, cand):
        a, u, w, d = cand
        nn = u * math.cos(math.radians(a)) + w * math.sin(math.radians(a))  # target card normal
        cur = N[i]; ax = d
        # rotation about the axis through the attach point taking the current normal onto nn (both perpendicular to d)
        ang = math.atan2(float(np.cross(cur, nn) @ ax), float(cur @ nn))
        c, s = math.cos(ang), math.sin(ang)
        Vc = V[i] - ATT[i]
        Vr = Vc * c + np.cross(ax, Vc) * s + ax * (Vc @ ax)[:, None] * (1 - c)
        Vr = Vr + ATT[i]
        return Vr
    def commit(i, Vr):
        V[i] = Vr; f = frame(Vr); O[i], E1[i], E2[i], N[i], Cc[i], R[i], Ar[i] = f
        AX[i] = E2[i] / np.linalg.norm(E2[i])
    N0 = N.copy()
    def turn(i, ang):
        ax = AX[i]; c, s_ = math.cos(ang), math.sin(ang); Vc = V[i] - ATT[i]
        commit(i, Vc * c + np.cross(ax, Vc) * s_ + ax * (Vc @ ax)[:, None] * (1 - c) + ATT[i])
    if replay is not None:
        RK = np.array([list(r[0]) + list(r[1]) for r in replay]).reshape(-1, 6); done = 0
        for i in range(n):
            if not len(RK): break
            dd = np.linalg.norm(RK - np.concatenate([N[i], AX[i]]), axis=1); j = int(dd.argmin())
            if dd[j] > 4e-3: continue
            turn(i, replay[j][2]); done += 1
        for i, c in enumerate(cl):
            for k in range(4): bm.verts[c[0] + k].co = Vector(V[i][k].tolist())
        return dict(cards=n, replayed=done, of=len(replay))
    st = dict(cards=n, coincident=0, rolled_c=0, left=0, stack_over=0, rolled_s=0)
    sk0 = np.array([stack(i, N[i], Cc[i]) for i in range(n)]); st["p90_before"] = round(float(np.percentile(sk0, 90)), 3)
    st["p50_before"] = round(float(np.percentile(sk0, 50)), 3)
    # (1) coincident cards
    for i in range(n):
        if not conflicts(i, O[i], E1[i], E2[i], N[i]): continue
        st["coincident"] += 1; best = None
        for cand in candidates(i):
            Vr = rolled(i, cand)
            if float(Vr[:, 2].min()) < zlim[i] - 1e-9: continue
            fr = frame(Vr); k = conflicts(i, fr[0], fr[1], fr[2], fr[3])
            sc = (k, stack(i, fr[3], fr[4]))
            if best is None or sc < best[0]: best = (sc, Vr)
            if k == 0 and sc[1] < smax: break
        if best is not None and best[0][0] < conflicts(i, O[i], E1[i], E2[i], N[i]):
            commit(i, best[1]); st["rolled_c"] += 1
        if conflicts(i, O[i], E1[i], E2[i], N[i]): st["left"] += 1
    # (2) parallel stacks, worst first
    for rd in range(DC.get("rounds", 2)):
        sk = np.array([stack(i, N[i], Cc[i]) for i in range(n)])
        if rd == 0: st["stack_over"] = int((sk >= smax).sum())
        for i in np.argsort(-sk):
            if sk[i] < smax: break
            cur = stack(i, N[i], Cc[i]); best = None
            for cand in candidates(i):
                Vr = rolled(i, cand)
                if float(Vr[:, 2].min()) < zlim[i] - 1e-9: continue
                fr = frame(Vr)
                if conflicts(i, fr[0], fr[1], fr[2], fr[3]): continue
                sc = stack(i, fr[3], fr[4])
                if best is None or sc < best[0]: best = (sc, Vr)
            if best is not None and best[0] < 0.7 * cur: commit(i, best[1]); st["rolled_s"] += 1
    VW = DC.get("view")
    if VW:  # (3) viewing-sector streak rule (header)
        sc_ = 1.0 / base_cones.SHIP_SCALE
        def cams(azs, radii):
            return np.array([[r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), VW.get("eye", 1.3)] for a in azs for r in radii]) * sc_
        a0, a1 = VW.get("az", (-50, -10)); rad = VW.get("radii", (3, 4, 5))
        CS = cams(np.arange(a0, a1 + 1e-6, 10.0), rad); CO = cams(np.arange(0.0, 360.0, 30.0), rad)
        sd = math.sin(math.radians(VW.get("deg", 10.0))); z0_, z1_ = VW.get("zr", (1.4, 2.4)); wo = VW.get("other", 0.25)
        def edge(nn, cen, C_):
            d = C_ - cen; d /= np.linalg.norm(d, axis=1)[:, None]
            return float((np.abs(d @ nn) < sd).mean())
        def vscore(nn, cen): return edge(nn, cen, CS) + wo * edge(nn, cen, CO)
        st["view_flagged"] = st["view_rolled"] = 0
        for i in range(n):
            zc = Cc[i][2] * base_cones.SHIP_SCALE
            if not (z0_ <= zc <= z1_): continue
            e0 = edge(N[i], Cc[i], CS)
            if e0 < VW.get("frac", 0.3): continue
            st["view_flagged"] += 1; cur = vscore(N[i], Cc[i]); best = None
            for cand in candidates(i):
                Vr = rolled(i, cand)
                if float(Vr[:, 2].min()) < zlim[i] - 1e-9: continue
                fr = frame(Vr)
                if conflicts(i, fr[0], fr[1], fr[2], fr[3]): continue
                if stack(i, fr[3], fr[4]) >= max(smax, stack(i, N[i], Cc[i]) * 1.1): continue
                sc = vscore(fr[3], fr[4])
                if best is None or sc < best[0]: best = (sc, Vr)
            if best is not None and best[0] < cur - 1e-9 and edge(frame(best[1])[3], frame(best[1])[4], CS) < e0:
                commit(i, best[1]); st["view_rolled"] += 1
    sk1 = np.array([stack(i, N[i], Cc[i]) for i in range(n)]); st["p90_after"] = round(float(np.percentile(sk1, 90)), 3)
    st["p50_after"] = round(float(np.percentile(sk1, 50)), 3)
    st["still_over"] = int((sk1 >= smax).sum())
    if record is not None:
        record.clear()
        for i in range(n):
            ang = math.atan2(float(np.cross(N0[i], N[i]) @ AX[i]), float(N0[i] @ N[i]))
            if abs(ang) > 1e-6: record.append((N0[i].tolist(), AX[i].tolist(), ang))
    for i, c in enumerate(cl):
        for k in range(4): bm.verts[c[0] + k].co = Vector(V[i][k].tolist())
    return st

def rand_unit(rng):
    v = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))); return v.normalized()

def orient_normal(rng, d, flat):
    r = rand_unit(rng); r = (r - d * r.dot(d)).normalized()
    u = (UP - d * UP.dot(d))
    if u.length < 1e-3: return r
    return r.lerp(u.normalized(), flat).normalized()

def terminal_ends(branches):
    """Branches whose end does not continue into a child branch (their tips need foliage). A merged parent
    (cont) shares its continuation's end, which is counted on the continuation. Prop roots (K3) end in the ground."""
    starts = [(b.pts[0], b.depth) for b in branches]
    return [b for b in branches if getattr(b, "cont", None) is None and not getattr(b, "prop", False)
            and not any(dep > b.depth and (p - b.pts[-1]).length < 0.2 for p, dep in starts)]

def limb_chain(branches, b):
    """Members of the merged tube ending in terminal branch b (head first): parents that continue into it (merge)."""
    up = {id(x.cont): x for x in branches if getattr(x, "cont", None) is not None}
    ch = [b]
    while id(ch[0]) in up: ch.insert(0, up[id(ch[0])])
    return ch

def low_cut(branches):
    """low_tips cut: indices of tube heads whose whole merged chain lies below `cut` m and has no other branch rooted
    on it (a bare ground limb is dropped, not leafed; it never carries cards, so no card moves)."""
    LT = CFG.get("low_tips")
    if not LT or not LT.get("cut"): return set()
    out = set(); idx = {id(x): i for i, x in enumerate(branches)}
    for b in terminal_ends(branches):
        ch = limb_chain(branches, b)
        if ch[0].depth == 0 or max(p.z for x in ch for p in x.pts) >= LT["cut"]: continue
        ids = {id(x) for x in ch}
        if any(id(c) not in ids and c.depth > ch[0].depth and min((c.pts[0] - p).length for x in ch for p in x.pts) < 0.2
               for c in branches): continue
        out.add(idx[id(ch[0])])
    return out

def sprig_crown(bm, uvl, branches, rng, count, size, fold, lod1=False, keep=None, probe=None, roles=None):
    """keep (lod1_subset): place the LOD0 cards with the LOD0 random sequence, but build only the tip cards plus
    a `keep` share of the others, `grow` times larger around the same attach point (LOD1 = LOD0 thinned).
    probe (crown roles, first pass): a list that gets (A, d, size, kind) per placed card instead of any geometry;
    roles (second pass): per placed card "full" or "out" (see card_roles); the card keeps its place, direction and roll
    and only its atlas cell (and the cell's `scale`) changes, falling back to the drawn cell if the new one would not fit."""
    C = CFG["crown"]
    branches = [b for b in branches if not getattr(b, "prop", False)]  # K3 prop roots carry no cards
    cells = json.load(open(TEX + f"{TEXN}_Leaves_Cards.json"))["cells"]
    md = C["mindepth"]
    if lod1 and CFG.get("lod1_mindepth") is not None: md = CFG["lod1_mindepth"]
    twigs = [b for b in branches if (b.depth >= md or getattr(b, "leafy", None)) and not getattr(b, "sides", None)]
    lens = [sum((b.pts[i + 1] - b.pts[i]).length for i in range(len(b.pts) - 1))
            * ((getattr(b, "leafy", None) or {}).get("w", 1.0)) for b in twigs]
    cards = []  # every placed card (counts drive the loops below); dropped subset cards have first = None
    krng = random.Random(7919)  # own sequence: the subset choice never shifts the placement draws
    trng = random.Random(6007)  # own sequence for roll_tilt: card positions/directions stay those of the plain build
    HS = C.get("hang_side") if C["mode"] == "sprig" else None  # opt-in: side-view hanging-shoot cells (see header)
    hrng = random.Random(6131) if HS else None  # own sequence for hang_side jitter (no draws when unset)
    srng = random.Random(5381)  # own sequence for size_jitter
    CHAIN_UP = {id(x.cont): x for x in branches if getattr(x, "cont", None) is not None}  # floor_base: merged chain heads
    FBN = [0]  # floor_base: cards levelled
    KIND = ["tip"]  # which loop places the card (crown roles: tip / main / fill / low / hang)
    MD = C.get("mound") if C["mode"] == "sprig" else None  # opt-in K-H: lobed, holed chenopod dome (see header)
    MDN = [0, 0, 0]  # mound: cards skipped in gaps, tip/low cards shrunk in gaps, cards skipped outside the outline
    if MD:
        mrng = random.Random(MD.get("seed", 6151))  # own sequence: setup only, no per-card draws
        mph = (mrng.uniform(0.0, 2 * math.pi), mrng.uniform(0.0, 2 * math.pi))
        mc0 = Vector(MD.get("c", (0.0, 0.0, 0.0))); ML = MD.get("lobes", 4); MA = MD.get("amp", 0.22)
        mhc = []
        for _ in range(MD.get("holes", 7)):  # bump centres, area-uniform on the upper unit hemisphere
            z, a = mrng.uniform(0.0, 0.95), mrng.uniform(0.0, 2 * math.pi); q = math.sqrt(1.0 - z * z)
            mhc.append(Vector((q * math.cos(a), q * math.sin(a), z)))
        mhs2 = MD.get("hole_size", 0.45) ** 2
        def m_norm(p):  # (radius in lobed-dome units, unit direction) of a point
            q = p - mc0; az = math.atan2(q.y, q.x)
            R = MD["r"] * (1.0 + MA * (0.6 * math.cos(ML * az + mph[0]) + 0.4 * math.cos((ML + 1) * az + mph[1])))
            v = Vector((q.x / R, q.y / R, max(q.z, 0.0) / MD["h"])); s = v.length
            return s, (v / s if s > 1e-9 else UP)
        m_field = lambda u: sum(math.exp(-(1.0 - u.dot(c)) / mhs2) for c in mhc)
        mthr = None
        if MD.get("open", 0.25) > 0.0:  # threshold: `open` of a Fibonacci grid of hemisphere directions is gap
            ga, fv = math.pi * (3.0 - math.sqrt(5.0)), []
            for i in range(2000):
                z = (i + 0.5) / 2000; q = math.sqrt(1.0 - z * z)
                fv.append(m_field(Vector((q * math.cos(i * ga), q * math.sin(i * ga), z))))
            fv.sort(); mthr = fv[min(len(fv) - 1, int(len(fv) * (1.0 - MD.get("open", 0.25))))]
    def place(b, t, d0, hang=False, nrm=None, exact=True, ub=None, aim=None, free=False):
        UB = C["upbias"] if ub is None else ub  # ub: per-card upbias (tip_upbias on ground-stem tips)
        A, r, d = point_at(b, t)
        sz = size * rng.uniform(0.85, 1.15)
        if C.get("size_top") is not None:  # cards shrink toward the top (conifer spire): size x size_top at `height`
            sz *= 1.0 + (C["size_top"] - 1.0) * max(0.0, min(1.0, A.z / CFG["height"]))
        if C.get("size_jitter"): sz *= srng.uniform(*C["size_jitter"])  # opt-in: wider card size spread
        if CFG.get("clear"):
            if in_clear(A): return False
            ok = False
            for k in range(12):  # reroute (then shrink): a card may not reach into a keep-out volume
                if k == 8: sz *= 0.6
                if k == 10: sz *= 0.6
                d = d0.normalized() if free else ((-UP * 1.0 + rand_unit(rng) * 0.35) if hang else (d0 + rand_unit(rng) * C["tilt"] + UP * UB)).normalized()
                e1 = d.orthogonal().normalized(); e2 = d.cross(e1)  # the card is sz wide in an unknown roll
                if not any(in_clear(A + d * sz * f + e * sz * 0.5) for f in (0.0, 0.35, 0.7, 1.0)
                           for e in (Vector(), e1, -e1, e2, -e2, (e1 + e2) * 0.7072, (e1 - e2) * 0.7072,
                                     (e2 - e1) * 0.7072, -(e1 + e2) * 0.7072)): ok = True; break
            if not ok: return False
        else:
            d = d0.normalized() if free else ((-UP + rand_unit(rng) * 0.35) if hang else (d0 + rand_unit(rng) * C["tilt"] + UP * UB)).normalized()
        roll, cell = nrm if nrm is not None else rand_unit(rng), rng.choice(hang_cells if hang and hang_cells else cards_cells)
        if C.get("cell_scale"):  # opt-in (sprig): the drawn cell's Cards.json "scale" (card length multiplier, default 1)
            sz *= cell.get("scale", 1.0)  # so a cell drawn with bigger leaves builds the same leaf size in metres; no draws
        fl = C.get("flat", 0.0) if C["mode"] == "sprig" and not hang else 0.0
        if fl:  # flat (sprig): cards lie toward horizontal with their face toward the sky (layered flat crowns)
            if Vector((d.x, d.y, 0.0)).length > 1e-6: d = Vector((d.x, d.y, d.z * (1.0 - fl))).normalized()
            roll = roll.lerp(UP, fl).normalized()
        MR = C.get("max_rise") if C["mode"] == "sprig" and not hang and not free else None  # free: stem_cover exact directions
        MF = C.get("max_fall") if C["mode"] == "sprig" and not hang and not free else None
        for lim, bad in ((MR, MR is not None and d.z > math.sin(math.radians(MR or 0.0))),
                         (None if MF is None else -MF, MF is not None and d.z < -math.sin(math.radians(MF or 0.0)))):
            if not bad: continue  # opt-in: card tip clamped to <= max_rise / >= -max_fall deg, heading kept
            h = Vector((d.x, d.y, 0.0))
            if h.length < 1e-6: h = Vector((A.x, A.y, 0.0)) if Vector((A.x, A.y, 0.0)).length > 1e-6 else Vector((1.0, 0.0, 0.0))
            h.normalize(); d = (h * math.cos(math.radians(lim)) + UP * math.sin(math.radians(lim))).normalized()
        if aim is not None: d = aim(A, d)  # low_tips out: re-aimed tip-out
        SF = C.get("surface") if C["mode"] == "sprig" and not hang else None
        if SF:  # opt-in (sprig, clipped topiary): the card lies along the level surface through A of the ellipsoid
            c0 = b.pts[0] + UP * SF.get("lift", 0.0) if SF["c"] == "root" else Vector(SF["c"])  # "root": one dome per twig (cloud pads)
            q = A - c0; R2 = [x * x for x in SF["rad"]]  # (c, rad), face out, painted twig still on A
            g = Vector((q.x / R2[0], q.y / R2[1], q.z / R2[2]))
            GS = SF.get("p") or SF.get("shape")  # opt-in: superellipsoid (clipped box) / cone shell (shell_rho)
            if GS: g = shell_grad(q, SF["rad"], SF)
            if g.length > 1e-9:
                n = g.normalized(); tv = d - n * d.dot(n)  # (tv/bv: place() keeps its own b and t)
                if SF.get("skin"): A = A + n * r * SF["skin"]  # opt-in: root on the outer side of its twig (covers it)
                tv = (tv if tv.length > 1e-4 else n.orthogonal()).normalized()
                if GS:  # the far end put back on the level surface through A (radially from c0): flat faces dip 0,
                    lv = shell_rho(A - c0, SF["rad"], SF); F = A + tv * sz  # edges and the cone tip bend the card down
                    rf = shell_rho(F - c0, SF["rad"], SF)
                    if rf > 1e-9: F = c0 + (F - c0) * (lv / rf)
                    w = F - A
                    dip = min(math.radians(40), max(0.0, math.atan2(-w.dot(n), max(1e-6, w.dot(tv))))) * SF.get("chord", 1.0)
                else:
                    k = (tv.x * tv.x / R2[0] + tv.y * tv.y / R2[1] + tv.z * tv.z / R2[2]) / g.length  # normal curvature along tv
                    dip = math.asin(min(0.64, sz * k * 0.5)) * SF.get("chord", 1.0)  # chord: far end back on the surface (<= 40 deg)
                d = (tv * math.cos(dip) - n * math.sin(dip)).normalized()
                if SF.get("rise"):  # opt-in: the card tilts lo..hi deg out of the face (a hash of its root, no random
                    hs = math.sin(A.x * 12.9898 + A.y * 78.233 + A.z * 37.719) * 43758.5453  # draws): leafy tips stand
                    a = math.radians(SF["rise"][0] + (SF["rise"][1] - SF["rise"][0]) * (hs - math.floor(hs)))  # proud
                    d = (d * math.cos(a) + n * math.sin(a)).normalized()  # of a clipped face: a broken, leafy outline
                n = (n - d * n.dot(d)).normalized(); roll = n
                if SF.get("max_up") is not None:  # smallest roll about d that keeps |normal.z| <= cos(max_up)
                    m = math.cos(math.radians(SF["max_up"])); bv = d.cross(n); Rm = math.hypot(n.z, bv.z)
                    if Rm > m:
                        p0 = math.atan2(bv.z, n.z); al = math.acos(m / Rm)
                        ph = min(((p0 + s * al + o + math.pi) % (2 * math.pi) - math.pi
                                  for s in (-1, 1) for o in (0.0, math.pi)), key=abs)
                        roll = n * math.cos(ph) + bv * math.sin(ph)
        RT = C.get("roll_tilt") if C["mode"] == "sprig" and not hang else None
        if RT:  # opt-in (sprig): roll each card about its own axis d so its plane stands RT deg (lo, hi) off the plane
            u = UP - d * UP.dot(d)  # through d and the horizontal: no card faces the sky flat (mat shrubs read as rosettes)
            if u.length > 1e-3:
                u.normalize(); a = math.radians(trng.uniform(*RT)) * (1.0 if trng.random() < 0.5 else -1.0)
                roll = (u * math.cos(a) + d.cross(u) * math.sin(a)).normalized()
        FO = C.get("face_out") if C["mode"] == "sprig" and not hang else None
        if FO:  # opt-in (sprig): the card face turns toward the outward normal of a shell (c, rad) at its root, axis kept
            q = A - Vector(FO["c"]); R2 = [x * x for x in FO["rad"]]  # (no edge-on cards seen from outside; no draws)
            g = Vector((q.x / R2[0], q.y / R2[1], q.z / R2[2]))
            if g.length > 1e-9:
                w = roll if roll.dot(g) >= 0.0 else -roll  # the card is two-sided: start from the face nearer the normal
                t = w.lerp(g.normalized(), FO.get("k", 0.8))
                if (t - d * t.dot(d)).length > 1e-3: roll = t.normalized()
        if HS and not hang and not (free and nrm is not None):  # opt-in hang_side (stem_cover curtain cards keep their roll)
            if HS.get("out", True):  # a heading back toward the trunk is mirrored outward (radial part flipped)
                rr = Vector((A.x, A.y, 0.0))
                if rr.length > 1e-3:
                    rr.normalize(); k = d.x * rr.x + d.y * rr.y
                    if k < 0.0: d = (d - rr * (2.0 * k)).normalized()
            nh = UP.cross(d)  # roll = UP x d: side = n x d = -(UP perpendicular to d), i.e. +u hangs down
            if nh.length > 1e-3:
                nh.normalize()
                if HS.get("side", 1) < 0: nh = -nh
                a = math.radians(hrng.uniform(-1.0, 1.0) * HS.get("jitter", 20.0))
                roll = (nh * math.cos(a) + d.cross(nh) * math.sin(a)).normalized()
        if SF and SF.get("end_yaw") and g.length > 1e-9 and abs(g.x) > 0.7 * g.length:  # opt-in (header: crown surface
            q_ = end_yaw_q(A, SF["end_yaw"]); d, roll = q_ @ d, q_ @ roll  # end_yaw): an end-face card turned off its plane
        if SF and (SF.get("clamp") is not None or SF.get("clamp_m") is not None):  # opt-in: every corner inside the
            CRd = [x + m_ for x, m_ in zip(SF["rad"], clamp_m3(SF))] if SF.get("clamp_m") is not None else SF["rad"]  # shell (shell_rho):
            CTl = 0.0 if SF.get("clamp_m") is not None else SF["clamp"]  # 1 + clamp, or the shell grown by clamp_m m
            def _fit(dd, rr, s):  # clipped face and its edges stay crisp; no draws
                return max(shell_rho(x - c0, CRd, SF) for x in sprig_card(bm, uvl, A, dd, rr, s, fold, cell, dry=True)) <= 1.0 + CTl
            if not _fit(d, roll, sz):
                ng = g.normalized() if g.length > 1e-9 else None  # first turn the card about the face normal at its root
                for ang in ((45, -45, 90, -90, 135, -135, 180) if ng is not None else ()):  # (a card over an edge
                    q_ = Quaternion(ng, math.radians(ang))  # lies along it instead), then shrink x0.8, up to 6 times
                    if _fit(q_ @ d, q_ @ roll, sz):
                        d, roll = q_ @ d, q_ @ roll; break
                else:
                    for _ in range(6):
                        sz *= 0.8
                        if _fit(d, roll, sz): break
        FB = None
        if C.get("floor_base") and C["mode"] == "sprig" and not hang:
            # opt-in floor_base: no card hangs below the base of its limb (where its merged chain leaves its parent)
            # towards the trunk: a card whose lowest corner is under that base and nearer the trunk axis than its root
            # is levelled (heading kept, tip no lower than its root) and laid face up, then fits() shrinks it (x0.75, up
            # to 5 times) or skips it until no corner is below min(base, root). No random draws; off = identical builds.
            h = b
            while id(h) in CHAIN_UP: h = CHAIN_UP[id(h)]
            lo = min(sprig_card(bm, uvl, A, d, roll, sz, fold, cell, dry=True), key=lambda x: x.z)
            if lo.z < h.pts[0].z and math.hypot(lo.x, lo.y) < math.hypot(A.x, A.y):
                if d.z < 0.0 and Vector((d.x, d.y, 0.0)).length > 1e-6: d = Vector((d.x, d.y, 0.0)).normalized()
                roll = (UP - d * UP.dot(d)).normalized() if (UP - d * UP.dot(d)).length > 1e-3 and not HS else roll
                FB = min(h.pts[0].z, A.z - 0.01); FBN[0] += 1
        if MD and not hang:  # opt-in K-H mound: gaps in the dome, lobed outline (header: crown mound)
            keep_tip = KIND[0] in ("tip", "low")
            if mthr is not None and m_field(m_norm(A + d * (sz * 0.5))[1]) >= mthr:
                if not keep_tip:
                    MDN[0] += 1; return False
                sz *= MD.get("hole_scale", 0.45); MDN[1] += 1
            for _ in range(6):
                if max(m_norm(x)[0] for x in sprig_card(bm, uvl, A, d, roll, sz, fold, cell, dry=True)) <= 1.0 + MD.get("tol", 0.05): break
                sz *= 0.8
            else:
                if not keep_tip:
                    MDN[2] += 1; return False
        def fits(cl, s, m=False):  # the card's real surface must stay out of keep-out volumes and above `ground` (shrunk)
            if exact and CFG.get("clear"):  # the real card surface (its back overhang and corners too) must stay out of the volumes
                q = sprig_card(bm, uvl, A, d, roll, s, fold, cl, dry=True, mirror=m)
                if any(in_clear(q[0].lerp(q[1], i / 4).lerp(q[3].lerp(q[2], i / 4), j / 4)) for i in range(5) for j in range(5)):
                    return None
            if C.get("ground") is not None:  # hanging cards stay above this height: shrink, then skip
                for _ in range(5):
                    if min(x.z for x in sprig_card(bm, uvl, A, d, roll, s, fold, cl, dry=True, mirror=m)) >= C["ground"]: break
                    s *= 0.75
                else:
                    return None
            if FB is not None:  # opt-in floor_base (above)
                for _ in range(5):
                    if min(x.z for x in sprig_card(bm, uvl, A, d, roll, s, fold, cl, dry=True, mirror=m)) >= FB: break
                    s *= 0.75
                else:
                    return None
            return s
        s0 = fits(cell, sz)  # the drawn cell decides whether the card is placed: roles/mirror never change the card count
        if s0 is None: return False
        idx = len(cards); mir = False
        if roles is not None or C.get("mirror"):
            # crown roles: the cell of the card's role (own per-card sequence, no shared draws), `scale` = its card length
            # multiplier; crown mirror: half the cards U-mirrored. Each falls back (unmirrored, then drawn cell) if it won't fit.
            M = (True, False) if C.get("mirror") and not HS and random.Random(7963 + idx).random() < 0.5 else (False,)
            cands = [(cell, sz)]
            if roles is not None:
                r = roles[idx]
                rc = (OUT[int(r[4:]) % len(OUT)] if r.startswith("out:")  # roles group: cells in turn along the branch
                      else random.Random(7951 + idx).choice(OUT if r == "out" else FULL))
                cands.insert(0, (rc, sz * rc.get("scale", 1.0)))
            for cl, s in cands:
                hit = next(((m, s2) for m in M for s2 in (fits(cl, s, m),) if s2 is not None), None)
                if hit: cell, (mir, s0) = cl, hit; break
        sz = s0
        if probe is not None: probe.append((A.copy(), d.copy(), sz, "hang" if hang else KIND[0], id(b), t))
        if keep is not None and t < 0.95 and krng.random() >= keep.get("keep", 0.5):
            cards.append((None, None, None, b, t)); return True
        if probe is not None: cards.append((-1, None, None, b, t)); return True
        first, grid, att = sprig_card(bm, uvl, A, d, roll, sz * (keep.get("grow", 1.3) if keep else 1.0), fold, cell, mirror=mir)
        cards.append((first, grid, att, b, t)); return True
    # opt-in crown cells=[i, ...] (sprig/bamboo): cards draw only these atlas cells (e.g. a dense clipped-surface cell for
    # topiary variants, open sprays for the free-growing ones); same single rng.choice per card, off = identical
    cards_cells = [cells[i] for i in C["cells"]] if C.get("cells") is not None else cells
    # opt-in vines cells=[i, ...]: the hanging vines cards draw only these cells (e.g. strand cells under a crown of
    # sprays); same single rng.choice per card, off = identical
    hang_cells = [cells[i] for i in CFG["vines"]["cells"]] if (CFG.get("vines") or {}).get("cells") is not None else None
    if roles is not None:  # crown roles: interior cards show "full" cells, the protruding ones lateral/shoot/sprig
        FULL = [c for c in cards_cells if c.get("role") == "full"]
        OUT = [c for c in cards_cells if c.get("role") in ("lateral", "shoot", "sprig")]
        assert FULL and OUT, "crown roles: the Cards.json cells need role full and lateral/shoot/sprig"
    bm.verts.ensure_lookup_table()
    # every terminal end above the leaf zone gets a card rooted just inside its cone cap; opt-in crown tip_upbias
    # (sprig, bamboo): the cards on ground-stem (culm) tips use this upbias instead of `upbias`, so a hanging-card
    # crown still dresses the nodding culm tip (no bare whip above the crown). No extra random draws: off = identical.
    for b in terminal_ends(branches):
        if b.pts[-1].z >= C["minz"] * 0.8:
            tt = C.get("tip_t", 0.97)  # opt-in crown tip_t: where every terminal end's card sits (0.995 = at the very end)
            _, _, d = point_at(b, tt)
            place(b, tt, d, ub=C.get("tip_upbias") if b.depth == 0 or C.get("tip_upbias_all") else None)
    fill = C.get("fill")  # share of the cards spread over the inner limbs to close the gaps between clumps
    if fill:
        KIND[0] = "fill"
        inner = [b for b in branches if b.depth >= fill["mindepth"]]
        ilens = [sum((b.pts[i + 1] - b.pts[i]).length for i in range(len(b.pts) - 1)) for b in inner]
        target = len(cards) + int(count * fill["frac"])
        base = size
        size = base * fill["size"]
        tries = 0
        while len(cards) < target and tries < count * 20:
            tries += 1
            b = rng.choices(inner, ilens)[0]
            t = rng.uniform(*fill.get("t", (0.35, 0.97)))  # opt-in t: where along the limb (a fork's bare limb roots)
            A, _, d = point_at(b, t)
            if A.z < fill.get("minz", C["minz"]): continue
            # lean toward the crown axis and up, so fill cards close the hollow between splayed limbs
            to_axis = Vector((-A.x, -A.y, 0.0))
            if to_axis.length > 1e-3: d = (d * 0.4 + to_axis.normalized() * fill.get("inward", 0.0) + UP * fill.get("up", 0.6)).normalized()
            place(b, t, d)
        size = base
    UF = C.get("fill_under")  # opt-in (sprig): extra cards on the inner limbs, out and down (the crown from below)
    if UF:
        KIND[0] = "fill"
        inner = [b for b in branches if b.depth >= UF.get("mindepth", 1)]
        ilens = [sum((b.pts[i + 1] - b.pts[i]).length for i in range(len(b.pts) - 1)) for b in inner]
        target = len(cards) + int(count * UF["frac"]); base = size; size = base * UF.get("size", 1.0); tries = 0
        while len(cards) < target and tries < count * 20:
            tries += 1
            b = rng.choices(inner, ilens)[0]; t = rng.uniform(0.3, 0.97); A, _, d = point_at(b, t)
            if A.z < UF.get("minz", C["minz"]): continue
            h = Vector((A.x, A.y, 0.0)); h = h.normalized() if h.length > 1e-3 else rand_unit(rng)
            place(b, t, (d * 0.3 + h * UF.get("out", 0.6) - UP * UF.get("down", 0.5)).normalized(), ub=0.0)
        size = base
    KIND[0] = "main"
    ST = C.get("stem_tip")
    if ST:  # opt-in: a leaf rosette on the top of every stem (leader), drawn before the per_tip clusters
        k = ST["n"] if not lod1 else max(2, int(ST["n"] * CFG.get("lod1_cards", 0.6)))
        for b in branches:
            if b.depth != 0 or b.pts[-1].z < C["minz"]: continue
            Lb = sum((b.pts[i + 1] - b.pts[i]).length for i in range(len(b.pts) - 1))
            for i in range(k):
                t = rng.uniform(max(0.0, 1.0 - ST.get("len", 1.0) / Lb), ST.get("to", 0.98)); az = rng.uniform(0.0, 2 * math.pi)
                if i == 0: t = ST.get("to", 0.98)  # one card right at the tip: the leader end never shows bare
                place(b, t, Vector((math.cos(az), math.sin(az), ST.get("rise", 0.4))).normalized())
    if C.get("per_tip"):  # dense clusters on the outer part of every leaf-bearing branch, gaps between them
        k = C["per_tip"] if not lod1 else max(2, int(C["per_tip"] * CFG.get("lod1_cards", 0.6)))
        for b in twigs:
            if b.pts[-1].z < C["minz"]: continue
            for i in range(k):
                t = rng.uniform(C.get("tip_from", 0.55), 0.98)
                if C.get("tip_even"): t = C.get("tip_from", 0.55) + (i + (t - C.get("tip_from", 0.55))) / k * (C.get("tip_to", 0.98) - C.get("tip_from", 0.55))
                _, _, d = point_at(b, t); place(b, t, d)
        count = len(cards)
    tries = 0
    NS = C.get("node_step")  # opt-in (bamboo): cards on ground stems cluster at node heights every NS m (leaf tiers)
    while len(cards) < count and tries < count * 20:
        tries += 1
        b = rng.choices(twigs, lens)[0]
        t = rng.uniform(0.2, 0.97)
        if getattr(b, "leafy", None):  # opt-in (limbs leafy): the same draw over the limb's own leaf range
            lo, hi = b.leafy.get("t", (0.2, 0.97)); t = lo + (t - 0.2) / 0.77 * (hi - lo)
        if NS and b.depth == 0:  # snap to the stem's tier heights; each stem's tiers shifted by its own golden-ratio phase
            k = twigs.index(b); Lb = lens[k]; ph = (k * 0.618034 % 1.0) * NS
            t = max(0.2, min(0.97, (round((t * Lb - ph) / NS) * NS + ph) / Lb))
        if point_at(b, t)[0].z < C["minz"]: continue
        _, _, d = point_at(b, t); place(b, t, d)
    V = CFG.get("vines")
    if V:  # hanging cards under limbs: draped foliage / epiphytes, rooted on the branch axis like the sprigs
        hosts = [b for b in branches if b.depth >= 1 and any(V["z"][0] <= p.z <= V["z"][1] for p in b.pts)]
        hl = [sum((b.pts[i + 1] - b.pts[i]).length for i in range(len(b.pts) - 1)) for b in hosts]
        base, size = size, V["size"] * (1.35 if size != C["size"] else 1.0)
        target, tries = len(cards) + int(V["count"] * ((count / C["count"]) if C["count"] else (CFG.get("lod1_cards", 0.6) if lod1 else 1.0))), 0
        while hosts and len(cards) < target and tries < V["count"] * 20:
            tries += 1
            b = rng.choices(hosts, hl)[0]; t = rng.uniform(0.15, 0.95)
            A = point_at(b, t)[0]
            # opt-in vines shrink=True: low hosts are kept and the crown's `ground` shrinks their cards (x0.75 steps)
            # instead of skipping every host less than one card length above the ground (curtains reaching the ground)
            if not (V["z"][0] <= A.z <= V["z"][1]) or (A.z - size < 0.3 and not V.get("shrink")): continue
            place(b, t, -UP, hang=True)
        size = base
    for b in branches:  # epiphytes / moss tufts hanging along explicit limbs (cards keep out of the volumes)
        for i in range(getattr(b, "epi", 0) if not lod1 else 0):
            place(b, rng.uniform(0.12, 0.92), -UP, hang=True)
    for k, Sc in enumerate(CFG.get("screens", ()) if not lod1 else ()):
        # foliage screen: hanging twigs from a limb over a box (centre, size w/h/d, facing az), packed with cards
        c0 = Vector(Sc["centre"]); w, h, dd = Sc["size"]; az = math.radians(Sc["facing"])
        f = Vector((math.cos(az), math.sin(az), 0.0)); sdir = Vector((-f.y, f.x, 0.0))
        hosts = [b for b in branches if getattr(b, "screen", None) == k]
        base, size = size, Sc.get("card", size)
        KIND[0] = "hang"
        made = tries = 0
        while hosts and made < Sc["count"] and tries < Sc["count"] * 30:
            tries += 1
            b = rng.choice(hosts); t = rng.uniform(0.1, 0.98); A = point_at(b, t)[0]
            q = A - c0
            if abs(q.dot(sdir)) > w / 2 or abs(q.dot(f)) > dd / 2: continue
            # cards hang sideways/down in the screen plane and face the viewer (normal ~ facing), so they cover
            d = (sdir * rng.uniform(-1.0, 1.0) - UP * rng.uniform(0.2, 1.0) + f * rng.uniform(-0.15, 0.15)).normalized()
            if A.z + d.z * size < c0.z - h / 2 - 0.2: continue
            n0 = len(cards); place(b, t, d, nrm=(f + rand_unit(rng) * 0.35).normalized(), exact=False)
            made += len(cards) - n0
        size = base
    LT = CFG.get("low_tips")
    if LT:  # bare low limbs: chains with fewer than `min` cards get `n` cards over their outer `reach` m, one at the tip
        KIND[0] = "low"
        rng = random.Random(7907)  # own sequence, placed last: every card above is unchanged (place() reads this rng)
        base, size = size, LT.get("size", size); g0 = C.get("ground"); C["ground"] = LT.get("ground", 0.1)
        cut = {id(branches[i]) for i in low_cut(branches)}
        blen = lambda x: sum((x.pts[i + 1] - x.pts[i]).length for i in range(len(x.pts) - 1))
        aim = None
        def aimer(out, orng):
            def aim(A, d):
                rad = Vector((A.x, A.y, 0.0)); h = Vector((d.x, d.y, 0.0))
                h = (rad.normalized() if rad.length > 1e-6 else Vector()) + (h.normalized() * 0.5 if h.length > 1e-6 else Vector())
                h = h.normalized() if h.length > 1e-6 else Vector((1.0, 0.0, 0.0))
                e = math.radians(orng.uniform(*out))
                return (h * math.cos(e) + UP * math.sin(e)).normalized()
            return aim
        if LT.get("out"):  # opt-in: low cards tip-out (radial + own heading) at lo..hi deg elevation, never hanging
            aim = aimer(LT["out"], random.Random(7937))
        tt = LT.get("tip_t", 0.97)  # the tip card's place on the tip member (header: low_tips tip_t)
        for b in terminal_ends(branches):
            ch = limb_chain(branches, b); ids = {id(x) for x in ch}
            if id(ch[0]) in cut or sum(id(c[3]) in ids for c in cards) >= LT.get("min", 3): continue
            segs = [(x, blen(x)) for x in reversed(ch)]  # tip member first
            for k in range(LT.get("n", 4)):
                s = (1.0 - tt) * blen(b) if k == 0 else rng.uniform(0.0, LT.get("reach", 1.0))  # arc length back from the tip
                for x, L in segs:
                    if s <= L or x is ch[0]: break
                    s -= L
                t = max(0.05, min(tt, 1.0 - s / max(L, 1e-6)))
                _, _, d = point_at(x, t); place(x, t, d, aim=aim)
        BR = LT.get("bare")
        if BR:  # opt-in (header: low_tips bare): cards along the bare outer part of a low limb
            lrng, rng = rng, random.Random(7949); lsize, size = size, BR.get("size", size)  # own sequence; the low sequence goes on unchanged below (crest)
            nb = 0; baim = aimer(BR["out"], random.Random(7951)) if BR.get("out") else aim
            for b in terminal_ends(branches):
                ch = limb_chain(branches, b)
                if id(ch[0]) in cut: continue
                boff, s = {}, 0.0  # member -> (arc position of its start on the chain, its length)
                for x in ch: boff[id(x)] = (s, blen(x)); s += blen(x)
                bat = sorted(boff[id(c[3])][0] + c[4] * boff[id(c[3])][1] for c in cards if id(c[3]) in boff)
                bed = [s * (1.0 - BR.get("share", 0.5))]
                bed += [q for q in bat if q > bed[0]] + [s]
                for b0, b1 in zip(bed, bed[1:]):
                    if b1 - b0 <= BR["run"]: continue
                    bn = int((b1 - b0) / BR["step"]); bps = [b0 + (b1 - b0) * bi / (bn + 1) for bi in range(1, bn + 1)]
                    if BR.get("out") and b1 >= s - BR["run"]: bps.append(s * 0.995)
                    for ba in bps:
                        x = next((y for y in ch if boff[id(y)][0] <= ba <= sum(boff[id(y)])), ch[-1])
                        t = max(0.05, min(0.97, (ba - boff[id(x)][0]) / max(boff[id(x)][1], 1e-6)))
                        bA, _, d = point_at(x, t)
                        if BR.get("zmax") is not None and bA.z > BR["zmax"]: continue
                        bn0 = len(cards); place(x, t, d, aim=baim); nb += len(cards) - bn0
            rng = lrng; size = lsize
            print("STAT low_tips bare cards", nb, flush=True)
        C["ground"] = g0
        if g0 is None: del C["ground"]
        size = base
    CR = C.get("crest")
    if CR:  # opt-in (sprig, weeping): sprays standing on the top of the arching limbs (header: crown crest)
        KIND[0] = "crest"
        crng = random.Random(CR.get("seed", 7993))  # own sequence, placed last: every card above is unchanged
        step, gc, band = CR.get("step", 0.25), CR.get("cell", 0.6), CR.get("band", 0.3)
        key = lambda p: (math.floor(p.x / gc), math.floor(p.y / gc))
        blen_c = lambda x: sum((x.pts[i + 1] - x.pts[i]).length for i in range(len(x.pts) - 1))
        samp, top = [], {}
        for b in branches:
            if b.depth < 1 or getattr(b, "sides", None): continue
            n = max(2, int(blen_c(b) / step) + 1)
            for i in range(n):
                t = 0.03 + 0.94 * i / (n - 1); A = point_at(b, t)[0]; k = key(A)
                top[k] = max(top.get(k, -1e9), A.z)
                if b.depth >= CR.get("mindepth", 1): samp.append((A.z, b, t))
        zmin = CR.get("zmin", 0.5) * CFG["height"]
        cand = sorted((s for s in samp if s[0] >= zmin and s[0] >= top[key(point_at(s[1], s[2])[0])] - band),
                      key=lambda s: -s[0])
        chosen = []
        for z, b, t in cand:
            A = point_at(b, t)[0]
            if any((A - q).length < CR.get("space", 0.55) for q, _, _ in chosen): continue
            chosen.append((A, b, t))
            if len(chosen) >= CR.get("n", 80): break
        ccells = [cells[i] for i in CR.get("cells", (0, 1, 2))]
        made = 0
        for A, b, t in sorted(chosen, key=lambda c: (c[0].x, c[0].y, c[0].z)):  # stable order for the draws
            _, _, dt = point_at(b, t)
            th = Vector((dt.x, dt.y, 0.0)); rad = Vector((A.x, A.y, 0.0))
            rad = rad.normalized() if rad.length > 1e-6 else Vector((1.0, 0.0, 0.0))
            th = th.normalized() if th.length > 0.2 else rad
            FL = CR.get("follow", False)  # lie along the limb's real tangent, tipped outward, never above it
            if FL and th.dot(rad) < 0.0: th = -th
            if CR.get("both", True) and crng.random() < 0.5: th = -th  # either way along the limb: both arch flanks
            e = math.radians(crng.uniform(*CR.get("rise", (-5.0, 20.0))))
            if FL:  # rise is relative to the limb tangent's slope (<= 0: the spray drapes down over the arch)
                dtn = dt.normalized() if dt.length > 1e-6 else th
                slope = math.asin(max(-1.0, min(1.0, dtn.z if dtn.dot(th) >= 0.0 else -dtn.z)))
                e = min(slope, 0.0) + min(e, 0.0)
            d = (th * math.cos(e) + UP * math.sin(e) + rad * CR.get("out", 0.15)).normalized()
            n0 = th.cross(UP).normalized()  # card in the limb's vertical plane, then faced out and up
            if n0.dot(rad) < 0.0: n0 = -n0
            ph = math.radians(crng.uniform(*CR.get("face_up", (20.0, 50.0))))
            nrm = n0 * math.cos(ph) + UP * math.sin(ph)
            sz = CR.get("size", 1.4) * crng.uniform(0.85, 1.15); cell = crng.choice(ccells)
            q = sprig_card(bm, uvl, A, d, nrm, sz, fold, cell, dry=True)
            if (CFG.get("clear") and any(in_clear(x) for x in q)) or min(x.z for x in q) < C.get("ground", 0.0): continue
            made += 1
            if probe is not None:
                probe.append((A.copy(), d.copy(), sz, "crest", id(b), t)); cards.append((-1, None, None, b, t)); continue
            first, grid, att = sprig_card(bm, uvl, A, d, nrm, sz * (keep.get("grow", 1.3) if keep else 1.0), fold, cell)
            cards.append((first, grid, att, b, t))
        if probe is None:
            print(f"STAT crest {'lod1' if lod1 else 'lod0'} candidates {len(cand)} cards {made} "
                  f"z {round(min((c[0].z for c in chosen), default=0.0), 2)}-{round(max((c[0].z for c in chosen), default=0.0), 2)}")
    SM = (C.get("stem_tip") or {}).get("mid")
    if SM:  # opt-in (header: crown stem_tip mid): cards along the middle of every leader, placed last
        KIND[0] = "main"
        rng = random.Random(SM.get("seed", 7951))  # own sequence, placed last: every card above is unchanged
        k = SM["n"] if not lod1 else max(1, int(SM["n"] * CFG.get("lod1_cards", 0.6)))
        lo, hi = SM.get("t", (0.45, 0.85))
        for b in branches:
            if b.depth != 0 or b.pts[-1].z < C["minz"]: continue
            for i in range(k):
                t = lo + (hi - lo) * (i + rng.uniform(0.0, 1.0)) / k  # stratified: spread along the stretch
                if point_at(b, t)[0].z < C["minz"]: continue
                az = rng.uniform(0.0, 2 * math.pi)
                place(b, t, Vector((math.cos(az), math.sin(az), SM.get("rise", 0.4))).normalized())
    SCV = C.get("stem_cover") if C["mode"] == "sprig" else None
    if SCV:  # opt-in (header: crown stem_cover): cards along the upper stem and an upright leader, placed last
        KIND[0] = "main"
        rng = random.Random(SCV.get("seed", 8011))  # own sequence, placed last: every card above is unchanged
        base = size; GA = math.radians(137.50776)
        k = SCV.get("n", 0) if (keep is not None or not lod1) else max(1, int(SCV.get("n", 0) * CFG.get("lod1_cards", 0.6))) if SCV.get("n") else 0
        lo, hi = SCV.get("t", (0.4, 0.97)); LD = SCV.get("leader"); CU = SCV.get("curtain")
        for b in branches:
            if b.depth != 0 or b.pts[-1].z < C["minz"]: continue
            Lb = sum((b.pts[i + 1] - b.pts[i]).length for i in range(len(b.pts) - 1))
            az0 = rng.uniform(0.0, 2 * math.pi); jobs = []
            for i in range(k):
                jobs.append((lo + (hi - lo) * (i + rng.uniform(0.0, 1.0)) / k, az0 + i * GA + rng.uniform(-0.3, 0.3),
                             SCV.get("dir", 1), rng.uniform(*SCV.get("lean", (8.0, 20.0))), SCV.get("size", 0.6)))
            if LD:
                tl = max(0.0, 1.0 - LD.get("len", 0.6) / max(Lb, 1e-6)); nl = LD.get("n", 3)
                for i in range(nl):
                    jobs.append((tl, az0 + i * 2 * math.pi / nl + rng.uniform(-0.2, 0.2), 1,
                                 rng.uniform(*LD.get("lean", (3.0, 10.0))), LD.get("size", 1.0)))
            for t, az, dr, ln, sm in jobs:
                if point_at(b, t)[0].z < C["minz"]: continue
                e = math.radians(ln); size = base * sm
                place(b, t, UP * (dr * math.cos(e)) + Vector((math.cos(az), math.sin(az), 0.0)) * math.sin(e), free=True)
        if CU:  # curtain: vertical hanging-shoot cards under the inner limbs, face turned out along the limb heading
            kc = CU["n"] if (keep is not None or not lod1) else max(1, int(CU["n"] * CFG.get("lod1_cards", 0.6)))
            zl, zh = CU.get("z", (0.45, 0.98))
            hosts = sorted((b for b in branches if b.depth == 1 and zl * CFG["height"] <= b.pts[0].z <= zh * CFG["height"]
                            and b.pts[0].z >= C["minz"] and len(b.pts) > 1), key=lambda b: (b.pts[0].z, b.pts[0].x, b.pts[0].y))
            for i in range(kc if hosts else 0):
                b = hosts[min(len(hosts) - 1, int((i + rng.uniform(0.0, 1.0)) / kc * len(hosts)))]
                Lb = sum((b.pts[j + 1] - b.pts[j]).length for j in range(len(b.pts) - 1))
                t = min(0.9, rng.uniform(*CU.get("reach", (0.15, 0.45))) / max(Lb, 1e-6))
                A = point_at(b, t)[0]; h = Vector((A.x, A.y, 0.0))
                h = h.normalized() if h.length > 1e-6 else Vector((1.0, 0.0, 0.0))
                e = math.radians(rng.uniform(*CU.get("lean", (0.0, 8.0)))); size = base * CU.get("size", 1.0)
                place(b, t, UP * (CU.get("dir", -1) * math.cos(e)) + h * math.sin(e), nrm=h * (1.0 if rng.random() < 0.5 else -1.0), free=True)
        size = base
    SI = (C.get("surface") or {}).get("inner") if C["mode"] == "sprig" else None
    if SI and probe is None:  # opt-in (header: crown surface inner): large cards on a shell just inside the clip surface
        SF = C["surface"]; c0 = Vector(SF["c"]); R = SF["rad"]; ins = SI.get("inset", 0.15)
        Rf = [x + m_ for x, m_ in zip(R, clamp_m3(SF))] if SF.get("clamp_m") is not None else R  # the fit shell (outer cards' clamp)
        if SI.get("fit_m") is not None:  # opt-in inner fit_m: the inner cards' own fit shell (m, or per axis (x, y, z))
            fm = SI["fit_m"] if isinstance(SI["fit_m"], (tuple, list)) else (SI["fit_m"],) * 3
            Rf = [R[i] + fm[i] for i in range(3)]
        ins = tuple(ins) if isinstance(ins, (tuple, list)) else (ins, ins, ins)
        Ri = [max(0.02, R[i] - ins[i]) for i in range(3)]; st = SI.get("step", 0.4); jit = SI.get("jitter", 35.0)
        icells = [cells[i] for i in SI.get("cells", range(len(cells)))]; irng = random.Random(SI.get("seed", 8053))
        def igrid(a, b, st=st):  # cell centres over [-a, a] x [-b, b], about `st` apart
            na, nb = max(1, round(2 * a / st)), max(1, round(2 * b / st))
            return [(-a + (i + 0.5) * 2 * a / na, -b + (j + 0.5) * 2 * b / nb) for i in range(na) for j in range(nb)]
        ipts = []
        for s in (1, -1):
            ipts += [Vector((u, s * Ri[1], v)) for u, v in igrid(Ri[0], Ri[2])]  # long faces
            ipts += [Vector((s * Ri[0], u, v)) for u, v in igrid(Ri[1], Ri[2])]  # ends
        ipts += [Vector((u, v, Ri[2])) for u, v in igrid(Ri[0], Ri[1])]  # top
        if SI.get("edge"):  # opt-in: a second card on every end column and along the top row of the long faces (the
            e = st * SI["edge"]; ga = igrid(Ri[0], Ri[2])  # joints and the top edge, where the fit shrinks cards most)
            us = sorted({round(u, 6) for u, _ in ga}); vs = sorted({round(v, 6) for _, v in ga})
            for s in (1, -1):
                ipts += [Vector((sx * (Ri[0] - e), s * Ri[1], v)) for sx in (1, -1) for v in vs]
                ipts += [Vector((u, s * Ri[1], Ri[2] - e)) for u in us]
        imade, ishrunk, iskip, islid = 0, 0, 0, 0; gnd = C.get("ground", 0.0) or 0.0
        ijobs = [(q, Ri, SI.get("size", 0.7), icells) for q in ipts]
        EN = SI.get("ends")
        if EN:  # opt-in inner ends (header): a layer of crown sprays on both end planes, drawn after the inner cards
            ei = EN.get("inset", 0.05); ei = tuple(ei) if isinstance(ei, (tuple, list)) else (ei, ei, ei)
            Re = [max(0.02, R[i] - ei[i]) for i in range(3)]
            ecells = [cells[i] for i in EN.get("cells", C.get("cells", range(len(cells))))]
            ijobs += [(Vector((s * Re[0], u, v)), Re, EN.get("size", C.get("size", 0.6)), ecells)
                      for s in (1, -1) for u, v in igrid(Re[1], Re[2], EN.get("step", st))]
        for q, Ri_, isz, icl in ijobs:
            q = q / max(1e-9, shell_rho(q, Ri_, SF)); n = shell_grad(q, Ri_, SF).normalized()  # onto the inner level surface
            ax = UP if abs(n.z) < 0.7 else Vector((1.0, 0.0, 0.0)); tv = (ax - n * ax.dot(n)).normalized()
            aj = math.radians(irng.uniform(-jit, jit)); fl = irng.random() < 0.5  # inner up: a side card never flipped
            a = aj + (math.pi if fl and not (SI.get("up") and abs(n.z) < 0.7) else 0.0)  # (its painted twig base down)
            d = (tv * math.cos(a) + n.cross(tv) * math.sin(a)).normalized()
            if SF.get("end_yaw") and abs(n.x) > 0.7:  # opt-in surface end_yaw: the end cards turned off the end plane
                q_ = end_yaw_q(c0 + q, SF["end_yaw"]); d, n = q_ @ d, q_ @ n
            sz = isz * irng.uniform(0.9, 1.1); cell = irng.choice(icl); mir = irng.random() < 0.5
            P = c0 + q
            for k in range(5):  # the card's centre (not its painted twig base: cells attach anywhere) on the point
                Q = sprig_card(bm, uvl, P, d, n, sz, 0.0, cell, dry=True, mirror=mir)
                sh = P - sum(Q, Vector()) / 4.0; lo = min(x.z for x in Q) + sh.z
                if lo < gnd: sh = sh + UP * (gnd - lo)  # lifted clear of the ground before any shrink
                A = P + sh; Q = [x + sh for x in Q]
                if SI.get("slide") and max(shell_rho(x - c0, Rf, SF) for x in Q) > 1.0:
                    for f in (0.985, 0.96, 0.93, 0.9):  # opt-in inner slide: moved in along the shell axes, size kept
                        m = Vector()
                        for i in range(3):
                            hi = max(x[i] - c0[i] for x in Q); lo_ = min(x[i] - c0[i] for x in Q)
                            if hi > Rf[i] * f: m[i] -= hi - Rf[i] * f
                            elif lo_ < -Rf[i] * f and i != 2: m[i] += -Rf[i] * f - lo_
                        A = A + m; Q = [x + m for x in Q]
                        if max(shell_rho(x - c0, Rf, SF) for x in Q) <= 1.0: islid += 1; break
                if max(shell_rho(x - c0, Rf, SF) for x in Q) <= 1.0 and min(x.z for x in Q) >= gnd - 1e-6: break
                sz *= 0.8; ishrunk += 1
            else:
                iskip += 1; continue
            sprig_card(bm, uvl, A, d, n, sz, 0.0, cell, mirror=mir); imade += 1
        print(f"STAT inner {'lod1' if lod1 else 'lod0'} points {len(ipts)} ends {len(ijobs) - len(ipts)} cards {imade} shrunk {ishrunk} slid {islid} "
              f"skipped {iskip} inner rad {[round(x, 3) for x in Ri]}")
    if C.get("floor_base") and probe is None: print(f"STAT floor_base {'lod1' if lod1 else 'lod0'} levelled {FBN[0]}")
    if MD and probe is None:
        print(f"STAT mound {'lod1' if lod1 else 'lod0'} gap_skipped {MDN[0]} gap_tips_shrunk {MDN[1]} "
              f"outline_skipped {MDN[2]} open {MD.get('open', 0.25)} lobes {MD.get('lobes', 4)}")
    return [c for c in cards if c[0] is not None]

def frond(bm, uvl, A, axis, rad, L, tilt, droop, twist, fold, cell, C, lod=None, bark=None):
    """One rosette frond: a strip of C['segs'] quads (2 per segment when folded) along a drooping arc. It leaves A
    (a point on the stem axis) along `rad` (unit, perpendicular to `axis`) at `tilt` deg above it and bends `droop` deg
    down toward the tip (bend ~ s^droop_pow), the cross direction rolling `twist` deg about the spine by the tip.
    The atlas cell's attach point (bottom-centre, branch_atlas.py) sits on A; the cell top is the tip; `crop` = share
    of the cell width used, `aspect` squeezes the width (1 = undistorted texture). fold > 0: the frond edges hang
    below the midrib (Λ section). Returns (first vertex, grid, attach) like sprig_card, or None if it hits the ground.
    lod=dict(segs, grow[, fold, base]) (--lods far level of a rosette crown): the frond is relaxed exactly as at LOD0
    (same segs and fold, so the same fronds survive and droop alike), then resampled: lod segs segments, its vertices on
    the LOD0 midrib and edges at the same arc fractions (UV v = arc fraction, as at LOD0), the width x grow, folded by
    the level's fold (default 0: unfolded, one quad per segment; LOD0's fold keeps the Λ that shades one half). base:
    the base row narrowed to that share of the width about the midrib, its UVs alike (the texture is cropped, not
    squeezed): the frond leaves the trunk at its petiole instead of a full-width edge (default 1 = full width).
    bark (crown clear_bark): (P0, P1, R0, R1, margin, exempt) tube segments; the frond is turned about `axis` until
    its surface clears them (outside `exempt` m of A), else dropped (returns None)."""
    segs = C.get("segs", 4); u0, v0, u1, v1 = cell["rect"]
    au = (cell["attach"][0] - u0) / (u1 - u0); av = (cell["attach"][1] - v0) / (v1 - v0)
    BL = 1 if C.get("below") and av > 1e-3 else 0  # opt-in (header: below): the basal lobes meshed behind the attach
    crop = min(C.get("crop", 1.0), 2 * min(au, 1 - au))
    asp = C["unsqueeze"] / cell["squeeze"] * C.get("width_mul", 1.0) if C.get("unsqueeze") and cell.get("squeeze") else C.get("aspect", 1.0)
    W = L / max(1.0 - av, 1e-3) * (u1 - u0) / (v1 - v0) * crop * asp
    side0 = axis.cross(rad).normalized(); dp = C.get("droop_pow", 1.5); rad0, droop0 = rad, droop
    SO = C.get("solid"); frames = []
    def strip(droop, fo=fold):
        pts, dirs = [A.copy()], []
        for i in range(segs):
            e = math.radians(tilt - droop * ((i + 0.5) / segs) ** dp)
            dirs.append(rad * math.cos(e) + axis * math.sin(e)); pts.append(pts[-1] + dirs[-1] * (L / segs))
        rows = []; frames.clear()
        for k, p in enumerate(pts):
            t = (dirs[max(0, k - 1)] + dirs[min(segs - 1, k)]).normalized()
            sd = (side0 - t * side0.dot(t)).normalized(); sd.rotate(Quaternion(t, math.radians(twist) * (1.0 if C.get("twist_flat") else k / segs)))
            nv = t.cross(sd); hang = nv * fo * W
            if SO: frames.append((p, sd, nv)); hang = -nv * SO.get("channel", 0.12) * W
            rows.append((p - sd * W / 2 - hang, p, p + sd * W / 2 - hang))
        if BL:  # one row behind A in the blade plane of row 0 (same side / hang offsets)
            p = A - dirs[0] * (L * av / max(1.0 - av, 1e-3)); r0 = rows[0]
            rows.insert(0, (p + (r0[0] - A), p, p + (r0[2] - A)))
        return pts, rows
    def clash(rows):  # bark clear_bark: min skin clearance of the frond surface (rows and 3 steps between) to the tubes
        P0, P1, R0, R1, mg, ex = bark
        Q = []
        for k in range(len(rows) - 1):
            for f in (0.0, 0.25, 0.5, 0.75):
                Q += [a.lerp(b2, f) for a, b2 in zip(rows[k], rows[k + 1])]
        Q += list(rows[-1]); Q = np.array([tuple(q) for q in Q if (q - A).length > ex])
        if not len(Q): return False
        D = P1 - P0; dd = np.maximum((D * D).sum(1), 1e-12)
        t = np.clip(((Q[:, None, :] - P0[None]) * D[None]).sum(2) / dd[None], 0.0, 1.0)
        g = np.linalg.norm(Q[:, None, :] - (P0[None] + t[..., None] * D[None]), axis=2) - (R0[None] + t * (R1 - R0)[None])
        return bool(g.min() < mg)
    for oa in ((0,) if bark is None else (0, 10, -10, 20, -20, 30, -30)):
        rad = rad0 if oa == 0 else Quaternion(axis, math.radians(oa)) @ rad0
        side0 = axis.cross(rad).normalized(); droop = droop0
        for _ in range(12):  # a frond may not reach the ground: relax its droop until the midrib clears 0.1 m and the
            pts, rows = strip(droop)  # frond edges (width, fold hang, twist) clear z = 0
            gc = C.get("clear", 0.0)  # opt-in: every frond point (midrib and edges) at least `clear` m above the ground
            mf = C.get("mid_floor", 0.1)  # opt-in (header): lowest midrib point (default 0.1 m)
            if min(p.z for p in pts) >= max(mf, gc) and min(q.z for r in rows for q in r) >= gc: break
            droop *= 0.8
        else:
            continue
        if bark is None or not clash(rows): break
    else:
        return None
    if SO: return solid_leaf(bm, uvl, frames, W * (lod.get("grow", 1.0) if lod else 1.0), cell, C, lod is not None)
    bw = 1.0  # base row width share (lod base)
    if lod is not None:
        n, g, fo, bw = lod["segs"], lod.get("grow", 1.0), lod.get("fold", 0.0), lod.get("base", 1.0)
        flat = strip(droop, fo)[1]  # the relaxed LOD0 arc, with the level's fold
        def at(f):
            x = f * segs; i = min(int(x), segs - 1); t = x - i
            return [a.lerp(b, t) for a, b in zip(flat[BL + i], flat[BL + i + 1])]
        rows = [tuple(p + (q - p) * g for q, p in zip(flat[0], (flat[0][1],) * 3))] if BL else []
        for k in range(n + 1):
            l, p, r = at(k / n); w = g * (bw if k == 0 else 1.0); rows.append((p + (l - p) * w, p, p + (r - p) * w))
        segs, fold = n, fo
    lus = (0.0, 0.5, 1.0) if fold > 0 else (0.0, 1.0)
    grid = ((0, 0), (.5, 0), (1, 0), (1, 1), (.5, 1), (0, 1)) if fold > 0 else ((0, 0), (1, 0), (1, 1), (0, 1))
    first = len(bm.verts); vv = []
    for k, row in enumerate(rows):  # rows 0 and 1 in grid order (attach_report reads the first quad by it)
        cols = (row if fold > 0 else (row[0], row[2]))
        order = list(range(len(lus)))[::-1] if k == 1 else list(range(len(lus)))
        made = {j: bm.verts.new(cols[j]) for j in order}; vv.append([made[j] for j in range(len(lus))])
    def uv(j, kk):
        k = kk - BL
        if k < 0: return (u0 + (au + (lus[j] - 0.5) * crop) * (u1 - u0), v0)  # below row: the cell bottom
        return (u0 + (au + (lus[j] - 0.5) * crop * (bw if k == 0 else 1.0)) * (u1 - u0), v0 + (av + (1 - av) * k / segs) * (v1 - v0))
    for k in range(segs + BL):
        for j in range(len(lus) - 1):
            q = ((j, k), (j + 1, k), (j + 1, k + 1), (j, k + 1))
            if C.get("_face_up"): q = q[::-1]
            f = bm.faces.new([vv[b][a] for a, b in q]); f.material_index = 1
            for loop, (a, b) in zip(f.loops, q): loop[uvl].uv = uv(a, b)
    return first, grid, (0.5, 1.0 if BL else 0.0)

def solid_leaf(bm, uvl, frames, W, cell, C, far):
    """the closed leaf of crown `solid` (header) on a relaxed frond's frames [(midrib point, side, up), ...]; returns as frond()"""
    SO = C["solid"]; cells = C["_cells"]; ci = cells.index(cell); cu = SO["under"] if SO.get("under") is not None else ci
    at = SO["at"]; st = SO["far"] if far else at; n = len(st) - 1; wd = lambda c, s: SO["w"][c][at.index(s)]
    up, low = [], []
    for k, s in enumerate(st):
        x = s * (len(frames) - 1); i = min(int(x), len(frames) - 2); (p0, s0, n0), (p1, s1, n1) = frames[i], frames[i + 1]; t = x - i
        p = p0.lerp(p1, t); sd = s0.lerp(s1, t).normalized(); nv = n0.lerp(n1, t).normalized(); w = W * wd(ci, s); e = nv * SO.get("channel", 0.12) * w
        row = (p - sd * w / 2 + e, p, p + sd * w / 2 + e); up.append(row)
        if k < n: low.append((row[0], p if k == n - 1 else p - nv * SO.get("thick", 0.14) * w, row[2]))
    first = len(bm.verts)
    def sheet(rows, c, order):
        r = cells[c]["rect"]; vv = []
        for k, row in enumerate(rows):  # row 1 made backwards: rows 0 and 1 in grid order (attach_report reads the first quad by it)
            js = (2, 1, 0) if k == 1 else (0, 1, 2); made = {j: bm.verts.new(row[j]) for j in js}; vv.append([made[j] for j in range(3)])
        for k in range(len(rows) - 1):
            for j in (0, 1):
                q = [((j, k), (j + 1, k), (j + 1, k + 1), (j, k + 1))[i] for i in order]
                f = bm.faces.new([vv[b][a] for a, b in q]); f.material_index = 1
                for l, (a, b) in zip(f.loops, q):
                    l[uvl].uv = ((r[0] + r[2]) / 2 + (a - 1) / 2 * wd(c, st[b]) * (r[2] - r[0]), r[1] + st[b] * (r[3] - r[1]))
    sheet(up, ci, (0, 3, 2, 1)); sheet(low, cu, (0, 1, 2, 3))
    return first, ((0, 0), (.5, 0), (1, 0), (1, 1), (.5, 1), (0, 1)), (0.5, 0.0)

def rosette_crown(bm, uvl, branches, rng, fold, lod=None):
    """Palm / tree fern / banana: fronds radiating from every stem top (terminal end above minz). Per head: `count`
    fronds on a golden-angle spiral (or interleaved over `spread` deg), age 0 (youngest, top, upright) .. 1 (oldest,
    `zone` m lower, flattest, most drooping); optional upright `young` spears and hanging `dead` fronds. lod: a far
    level's dict(segs, grow[, fold, base]): every frond with the same draws, resampled (frond lod)."""
    C = CFG["crown"]
    cells = json.load(open(TEX + f"{TEXN}_Leaves_Cards.json"))["cells"]
    live = [cells[i] for i in C.get("cells", range(len(cells)))]
    if C.get("solid"): C = dict(C, _cells=cells)
    blen = lambda b: sum((b.pts[i + 1] - b.pts[i]).length for i in range(len(b.pts) - 1))
    heads = [b for b in terminal_ends(branches) if b.pts[-1].z >= C.get("minz", 0.0) * 0.8]
    Lmax = max(blen(b) for b in heads); cards = []
    CR, AO = C.get("cell_rank"), C.get("az_out")  # opt-ins (header): cell by stem-length rank; frond faces outward
    rank = {id(b): i / max(1, len(heads) - 1) for i, b in enumerate(sorted(heads, key=lambda b: -blen(b)))} \
        if CR or C.get("age_rank") else {}
    def rank_cell(q, c0):  # band covering rank q (0 = longest stem); the cell in it by the live draw c0
        acc = 0.0; tot = sum(f for f, _ in CR)
        for f, band in CR:
            acc += f / tot
            if q <= acc + 1e-9: break
        return cells[band[live.index(c0) % len(band)]]
    jit = C.get("jitter", 6.0); spread = C.get("spread", 360.0)
    dleft = C["dead"].get("max") if C.get("dead") else None  # opt-in: dead fronds per plant (all heads), first heads first
    BK = None; ndrop = [0, 0]  # opt-in clear_bark: every meshed tube's segments (fronds tried, dropped)
    if C.get("clear_bark") is not None:
        sg = [(b2.pts[i], b2.pts[i + 1], b2.radii[i], b2.radii[i + 1]) for b2 in branches
              if getattr(b2, "merged_into", None) is None for i in range(len(b2.pts) - 1)]
        BK = [np.array([tuple(s[0]) for s in sg]), np.array([tuple(s[1]) for s in sg]),
              np.array([s[2] for s in sg]), np.array([s[3] for s in sg]), float(C["clear_bark"])]
    BK0 = BK
    for b in heads:
        if BK0 is not None and C.get("clear_bark_own") is False:
            o = [i for i, s in enumerate(sg) if not any(s[0] is q for q in b.pts)]
            BK = [a[o] for a in BK0[:4]] + BK0[4:]
        Lb = blen(b); sc = (Lb / Lmax) ** C.get("stem_scale", 0.7)
        axis = point_at(b, 1.0)[2].lerp(UP, C.get("upright", 0.6)).normalized()
        e1 = axis.orthogonal().normalized(); e2 = axis.cross(e1)
        AW = C.get("az_world")  # opt-in (header): frond azimuth measured from world +X, not a random per-head one
        if AW is not None: e1 = (Vector((1, 0, 0)) - axis * axis.x).normalized(); e2 = axis.cross(e1)
        hp = C.get("head_pow")  # opt-in: small heads (suckers) get count/young/dead x sc^head_pow and zone x sc
        hs = 1.0 if hp is None else sc ** (hp - 1.0)
        az0 = rng.uniform(0, 2 * math.pi); n = max(C.get("min_fronds", 3), round(C["count"] * sc * hs))
        if AW is not None: az0 = math.radians(AW)  # (the draw above is kept: the sequence stays the same)
        if AO is not None:
            rt = b
            while getattr(rt, "par", None) is not None: rt = rt.par
            hd = b.pts[-1] - rt.pts[0]; hd = hd - axis * hd.dot(axis)
            if hd.length > 1e-4:
                e1 = hd.normalized(); e2 = axis.cross(e1); az0 = math.radians(AO) * (az0 / math.pi - 1.0)
        specs = [("live", i / max(1, n - 1)) for i in range(n)]
        Y, D = C.get("young"), C.get("dead")
        if Y and Y.get("rank") is not None:  # opt-in (header): young fronds only on heads of that stem-length rank band
            q = rank.get(id(b), 0.0); yon = Y["rank"][0] - 1e-9 <= q <= Y["rank"][1] + 1e-9
            if yon and Y.get("replace"): specs = []
            if not yon: Y = None
        hn = (lambda k: k) if hp is None else (lambda k: round(k * sc ** hp))
        # dead n may be a (lo, hi) range: a per-head count (CoconutPalm review: 1-3 per head, not a 3-frond beard)
        dn = (rng.randint(*D["n"]) if isinstance(D["n"], (tuple, list)) else D["n"]) if D else 0
        nd = hn(dn)
        if dleft is not None: nd = min(nd, dleft); dleft -= nd
        specs += [("young", 0.0)] * (hn(Y["n"]) if Y else 0) + [("dead", 1.0)] * nd
        for i, (kind, age) in enumerate(specs):
            if kind == "live" and n == 1 and C.get("age_rank"): age = 1.0 - rank[id(b)]
            if spread >= 360: az = az0 + i * math.radians(137.508) + (math.radians(rng.uniform(-C["az_jit"], C["az_jit"])) if C.get("az_jit") else 0.0)
            else: az = az0 + math.radians(((i * 0.618034) % 1.0 - 0.5) * spread)
            rad = e1 * math.cos(az) + e2 * math.sin(az)
            S = {"live": C, "young": Y, "dead": D}[kind]
            lo, hi = S["tilt"]; tilt = hi + (lo - hi) * age + rng.uniform(-jit, jit)
            dlo, dhi = S["droop"]; droop = max(0.0, dlo + (dhi - dlo) * age + rng.uniform(-jit, jit))
            L = rng.uniform(*C["length"]) * sc * (S.get("length", 1.0) if kind != "live" else 1.0)
            tw = rng.uniform(-1, 1) * C.get("twist", 0.0)
            z = Lb - C.get("top", 0.0) - C.get("zone", 0.3) * age * (1.0 if hp is None else sc)
            if kind == "dead":
                dz = rng.uniform(0, D.get("zone", 0.4))
                if D.get("start") is not None: z = Lb - C.get("top", 0.0) - D["start"]  # opt-in: skirt from just under the head
                z -= dz
                if D.get("tilt_z"):  # opt-in: the top dead fronds splay out (tilt hi), the lowest hang (lo): a flared skirt
                    tilt = hi + (lo - hi) * dz / max(D.get("zone", 0.4), 1e-6) + (tilt - lo)  # (tilt - lo) = its jitter
            if kind == "young": tilt = rng.uniform(lo, hi)
            A, rA = point_at(b, max(0.0, min(1.0, z / Lb)))[:2]
            if kind == "dead" and D.get("out"): A = A + rad * (rA * D["out"])
            cell = cells[S["cell"]] if kind != "live" and S.get("cell") is not None else rng.choice(live)
            if CR and kind == "live": cell = rank_cell(rank[id(b)], cell)
            CC = dict(C, aspect=C.get("aspect", 1.0) * S["width"], width_mul=S["width"]) if kind != "live" and S.get("width") else C  # narrow spears
            if kind == "dead" and C.get("solid"): CC = dict(CC, solid=dict(C["solid"], under=None))  # a dry leaf is dry on both sides
            if kind == "dead" and D.get("flat"): CC = dict(CC, solid=None, segs=D["flat"], _face_up=True)
            if kind == "dead" and D.get("clear") is not None: CC = dict(CC, clear=D["clear"], mid_floor=D.get("mid_floor", D["clear"]))
            bk = None if BK is None else tuple(BK) + (1.5 * point_at(b, max(0.0, min(1.0, z / Lb)))[1] + 0.1,)
            r = frond(bm, uvl, A, axis, rad, L, tilt, droop, tw, fold, cell, CC, lod, bk)
            ndrop[0] += 1; ndrop[1] += r is None
            if r: cards.append(r + (b, 1.0))
        if C.get("bud"): tree_flowers.leaf_bud(bm, uvl, b.pts[-1], axis, b.radii[-1], C["bud"], cells)
    if BK is not None: print(f"STAT crown clear_bark {C['clear_bark']} {'far' if lod else 'lod0/1'} fronds {ndrop[0]} dropped {ndrop[1]}")
    return cards

def bare_behind(probe, branches):
    """crown roles `bare` helper: per probe card, the bare limb length (m) between the card's root and the nearest
    foliage behind it, walking back along its merged limb chain and on into the parent limb chains: foliage = another
    card's root or the root of a side branch whose subtree carries cards. A walk that reaches a stem (a chain with no
    parent) ends there: trunks are not counted as bare limb."""
    seg = lambda b: [(b.pts[i + 1] - b.pts[i]).length for i in range(len(b.pts) - 1)]
    def arc(b, f):  # arc length at point_at parameter f (by point index)
        s = seg(b); x = f * len(s); i = min(int(x), len(s) - 1)
        return sum(s[:i]) + s[i] * (x - i) if s else 0.0
    head, off = {}, {}  # branch id -> chain head id, arc of the branch start along the chain
    for b in branches:
        if getattr(b, "merged_into", None) is not None: continue
        h, a = b, 0.0
        while h is not None:
            head[id(h)] = id(b); off[id(h)] = a; a += sum(seg(h)); h = getattr(h, "cont", None)
    byid = {id(b): b for b in branches}
    marks = {}  # chain head id -> [(arc, owner)]: owner = ("card", i) or ("child", child chain head id)
    for i, p in enumerate(probe):
        marks.setdefault(head.get(p[4]), []).append((off.get(p[4], 0.0) + arc(byid[p[4]], p[5]), ("card", i)))
    parent, kids = {}, {}  # chain head -> (parent chain head, arc of its root on that chain); chain head -> child heads
    for c in branches:
        par = getattr(c, "par", None)
        if par is None or getattr(c, "merged_into", None) is not None or id(par) not in head: continue
        s = seg(par); q = c.pts[0]; best = (1e9, 0.0); a0 = 0.0
        for k in range(len(s)):
            u = par.pts[k + 1] - par.pts[k]; L = max(1e-9, s[k]); w = max(0.0, min(1.0, (q - par.pts[k]).dot(u) / (L * L)))
            dd = (par.pts[k] + u * w - q).length
            if dd < best[0]: best = (dd, a0 + w * L)
            a0 += L
        parent[id(c)] = (head[id(par)], off[id(par)] + best[1]); kids.setdefault(head[id(par)], []).append(id(c))
    leafy = {}
    def has_cards(h):  # the chain or any chain in its subtree carries a card
        if h not in leafy:
            leafy[h] = False
            leafy[h] = any(o[0] == "card" for _, o in marks.get(h, [])) or any(has_cards(k) for k in kids.get(h, []))
        return leafy[h]
    for h, (ph, a) in parent.items():
        if has_cards(h): marks.setdefault(ph, []).append((a, ("child", h)))
    def walk(h, a, excl):
        if h not in parent: return 0.0  # a stem (chain with no parent): the trunk is not bare limb
        ms = [x for x, o in marks.get(h, []) if o != excl and x < a - 1e-6]
        if ms: return a - max(ms)
        ph, pa = parent[h]
        return a + walk(ph, pa, ("child", h))
    out = [0.0] * len(probe)
    for i, p in enumerate(probe):
        h = head.get(p[4]); me = off.get(p[4], 0.0) + arc(byid[p[4]], p[5])
        out[i] = walk(h, me, ("card", i))
    return out

def card_roles(probe, frac=0.2, low=True, group=None, top=None, above=None, bare=None, branches=None, rin=None):
    """crown roles: "out" for the cards that stick out of the crown, "full" for the rest. The crown is the ellipsoid
    through the far card ends (A + d x size) of the tip and main cards: horizontal centre = their mean, horizontal
    radius = 90th percentile distance, vertical centre/radius from z10..z90. Out = the `frac` share of tip and main
    cards whose far end lies furthest out (stray tips and the silhouette edge), plus every low_tips card if `low`.
    Fill and hanging cards stay "full".
    group (opt-in): every non-hanging card on the same branch whose root lies within group x the median card length of
    an out card's root turns out too (the whole cluster on that tip), and the out cards of each branch get "out:<k>",
    k counting along the branch (by t) from a per-branch offset: the cells are taken in turn, neighbours differ.
    top / above (opt-in, rim and underside only): a card may turn out (as a seed, a low_tips card or a group member)
    only if its far end lies at or below zc + top x rz (the dome top keeps full cells) and its root at or above
    `above` m (low limbs by the trunk keep full cells); the `frac` share is still counted over all tip and main cards
    and taken from the furthest-out eligible ones.
    bare (opt-in, m): a card with more than `bare` m of bare limb behind its root on its limb chain (bare_behind) keeps
    a full cell: a long bare limb ending in a sparse sprig reads as a dead stick with a wisp (AleppoPineLean, review
    C1-med-spray3 r2 nit 4). Same frac share, taken from the next eligible cards. Off = identical builds.
    rin (opt-in): a card may turn out (seed, low_tips card or group member) only if its ROOT lies at or beyond `rin` in
    the crown ellipsoid's units (1 = the ellipsoid through the far card ends; roots farther in keep full cells), so a long
    shoot cell is never rooted deep inside the crown where it hangs as a stick (Laceleaf, review jpmaple_family_1105 #6)."""
    far = [(p[0] + p[1] * p[2]) for p in probe]
    ids = [i for i, p in enumerate(probe) if p[3] in ("tip", "main")]
    tz = [p[0].z for p in probe]
    zc, rz = 0.0, 1.0
    if ids:
        pct = lambda xs, q: sorted(xs)[min(len(xs) - 1, int(q * len(xs)))]
        z10, z90 = pct([far[i].z for i in ids], 0.1), pct([far[i].z for i in ids], 0.9)
        zc, rz = (z10 + z90) / 2, max(1e-3, (z90 - z10) / 2)
    bb = bare_behind(probe, branches) if bare is not None else None
    if ids and rin is not None:
        cx = sum(far[i].x for i in ids) / len(ids); cy = sum(far[i].y for i in ids) / len(ids)
        rh = max(1e-3, pct([math.hypot(far[i].x - cx, far[i].y - cy) for i in ids], 0.9))
    ok = lambda i: ((top is None or (far[i].z - zc) / rz <= top) and (above is None or tz[i] >= above)
                    and (bb is None or bb[i] <= bare)
                    and (rin is None or not ids or math.hypot(math.hypot(probe[i][0].x - cx, probe[i][0].y - cy) / rh,
                                                              (probe[i][0].z - zc) / rz) >= rin))
    roles = ["out" if low and p[3] == "low" and ok(i) else "full" for i, p in enumerate(probe)]
    if ids:
        cx = sum(far[i].x for i in ids) / len(ids); cy = sum(far[i].y for i in ids) / len(ids)
        rh = max(1e-3, pct([math.hypot(far[i].x - cx, far[i].y - cy) for i in ids], 0.9))
        sc = {i: math.hypot(math.hypot(far[i].x - cx, far[i].y - cy) / rh, (far[i].z - zc) / rz) for i in ids}
        for i in sorted((i for i in ids if ok(i)), key=lambda i: -sc[i])[:int(round(frac * len(ids)))]: roles[i] = "out"
    if not group: return roles
    reach = group * sorted(p[2] for p in probe)[len(probe) // 2]
    byb = {}
    for i, p in enumerate(probe): byb.setdefault(p[4], []).append(i)
    for s in [i for i, r in enumerate(roles) if r == "out"]:
        for j in byb[probe[s][4]]:
            if probe[j][3] != "hang" and (probe[j][0] - probe[s][0]).length <= reach and ok(j): roles[j] = "out"
    for b, js in byb.items():
        outs = sorted((j for j in js if roles[j] == "out"), key=lambda j: probe[j][5])
        k0 = random.Random(7951 + js[0]).randrange(3)
        for k, j in enumerate(outs): roles[j] = f"out:{k0 + k}"
    return roles

def crown(bm, uvl, branches, rng, count, size, fold, lod1=False, keep=None):
    C = CFG["crown"]; mode = C["mode"]
    if mode == "sprig":
        R = C.get("roles")
        if not R: return sprig_crown(bm, uvl, branches, rng, count, size, fold, lod1, keep)
        # opt-in crown roles=dict(frac=0.2, low=True): a dry first pass on a copy of the random state finds where each
        # card lands, the real pass places the very same cards and only swaps their cells by role (card count/tris kept)
        r1 = random.Random(); r1.setstate(rng.getstate()); probe = []
        sprig_crown(bm, uvl, branches, r1, count, size, fold, lod1, keep, probe=probe)
        roles = card_roles(probe, R.get("frac", 0.2), R.get("low", True), R.get("group"), R.get("top"), R.get("above"),
                           R.get("bare"), branches, R.get("rin"))
        n_out = sum(r.startswith("out") for r in roles)
        print(f"STAT crown roles {'lod1' if lod1 else 'lod0'} cards {len(probe)} out {n_out} "
              f"(low {sum(p[3] == 'low' for p in probe)}) full {len(roles) - n_out} mirror {'Y' if C.get('mirror') else 'N'}"
              + (f" group {R['group']}" if R.get("group") else "")
              + (f" top {R['top']}" if R.get("top") is not None else "") + (f" above {R['above']}" if R.get("above") is not None else ""))
        if R.get("bare") is not None:  # cards the bare-limb rule turned back to full (out without it), with their bare m
            bb = bare_behind(probe, branches)
            r0 = card_roles(probe, R.get("frac", 0.2), R.get("low", True), R.get("group"), R.get("top"), R.get("above"))
            kept = sorted((round(bb[i], 2), tuple(round(v, 2) for v in probe[i][0])) for i in range(len(probe))
                          if r0[i].startswith("out") and not roles[i].startswith("out"))
            print(f"STAT crown roles bare {R['bare']} {'lod1' if lod1 else 'lod0'} turned full {len(kept)} (bare m, root xyz) {kept}")
        return sprig_crown(bm, uvl, branches, rng, count, size, fold, lod1, keep, roles=roles)
    if mode == "cane":  # strips on the axes of the tubes just meshed (make_lod set MESHED for this level last)
        return tree_flowers.cane_strips(bm, uvl, branches, list(MESHED.values())[-1], C, json.load(open(TEX + f"{TEXN}_Leaves_Cards.json"))["cells"], keep)
    if mode == "rosette":  # lod1_subset (keep): fronds identical to LOD0 (unfolding moves the edges by fold x width);
        # a far level (keep with segs, make_lod lv): the same fronds resampled to fewer segments, width x grow, lv fold
        lod = dict(segs=keep["segs"], grow=keep.get("grow", 1.0), fold=keep.get("fold", 0.0), base=keep.get("base", 1.0)) \
            if keep is not None and keep.get("segs") else None
        return rosette_crown(bm, uvl, branches, rng, C.get("fold", 0.0) if keep is not None else fold, lod)
    cells = None  # atlas: each card shows one cell of <tex>_Leaves_Cards.json instead of the whole texture
    if C.get("atlas"):
        cells = json.load(open(TEX + f"{TEXN}_Leaves_Cards.json"))["cells"]
        if C["atlas"] is not True: cells = [cells[i] for i in C["atlas"]]
    pick = lambda: rng.choice(cells) if cells else None
    if mode == "twig":
        tips = [b for b in branches if b.depth >= C.get("mindepth", 1)]
        centre = Vector((0, 0, CFG["height"] * 0.7)); made = 0
        while made < count:
            b = rng.choices(tips, [2 if b.depth >= 2 else 1 for b in tips])[0]
            p, _, _ = point_at(b, rng.uniform(0.35, 1.0))
            if p.z < C["minz"]: continue
            out = p - centre; out.z *= 0.4; out.normalize()
            d = (out * C["out"] + Vector((rng.uniform(-.6, .6), rng.uniform(-.6, .6), rng.uniform(*C["upr"])))).normalized()
            if p.z + d.z * size * 1.25 < 0.15: continue  # hanging card would touch the ground
            nrm = orient_normal(rng, d, C["flat"]); s = size * rng.uniform(0.8, 1.2)
            card(bm, uvl, p, d, nrm, s, fold, pick()); made += 1
        return
    prng = random.Random(4243)  # ellipsoid `parts`: own sequence, so the shell choice never shifts the card draws
    for _ in range(count):
        ps = 1.0  # card size scale of the ellipsoid part (parts `size`)
        if mode == "spindle":
            h = rng.uniform(0, 1)
            z = C["z0"] + (C["z1"] - C["z0"]) * h
            cone = C.get("profile") == "cone"  # clipped topiary cone: rounded base up to `peak`, straight sides to the tip
            def prof_at(x):
                x = max(0.0, min(1.0, x))
                if cone: return max(0.08, math.sin(0.5 * math.pi * min(1.0, x / C["peak"])) if x < C["peak"] else (1 - x) / (1 - C["peak"]))
                pr = math.sin(math.pi * min(1.0, x / (2 * C["peak"]))) if x < C["peak"] else math.cos(0.5 * math.pi * (x - C["peak"]) / (1 - C["peak"]))
                return max(0.08, pr) ** 0.8
            rad = C["rmax"] * prof_at(h) * rng.uniform(*C.get("shell", (0.7, 1.0)))
            a = rng.uniform(0, 2 * math.pi); out = Vector((math.cos(a), math.sin(a), 0))
            p = Vector((0, 0, z)) + out * rad - out * size * 0.15
            d = (UP * 0.85 + out * 0.35 + rand_unit(rng) * 0.2).normalized()
            if z + size > C["z1"] + 0.1: d = UP.copy(); p.z = C["z1"] - size * rng.uniform(0.9, 1.3)
            nrm = orient_normal(rng, d, 0.0).lerp(out, 0.6)
            tg = C.get("tangent", 0.0)  # clipped topiary: cards lie along the profile surface (up the slope), facing out
            if tg:
                e = 0.01; hs = max(h, C["peak"] + e) if cone else h  # cone: the rounded base takes the side slope (no flared skirt)
                dr = C["rmax"] * (prof_at(hs + e) - prof_at(hs - e)); dz = 2 * e * (C["z1"] - C["z0"])
                sl = (UP * dz + out * dr).normalized(); sn = (out * dz - UP * dr).normalized()
                d = d.lerp(sl, tg).normalized(); nrm = nrm.lerp(sn, tg)
        else:  # ellipsoid shell
            c = Vector(C["c"]); R = Vector(C["rad"])
            if C.get("parts"):  # several overlapping shells (multi-domed crown, sucker clumps), picked by surface area
                Pt = C["parts"]
                e = prng.choices(Pt, [x["rad"][0] * x["rad"][1] + x["rad"][0] * x["rad"][2] + x["rad"][1] * x["rad"][2] for x in Pt])[0]
                c = Vector(e["c"]); R = Vector(e["rad"]); ps = e.get("size", 1.0)
            v = rand_unit(rng)
            if v.z < -0.35 and C.get("under", True): v.z = -v.z * 0.5  # few cards on the underside
            v.normalize(); k = rng.uniform(0.72, 1.0)
            LP = C.get("lumps")  # natural crown: the shell radius swells and dips with deterministic noise (bumpy outline)
            if LP: k *= 1.0 + LP["amp"] * noise.noise(Vector((v.x * R.x, v.y * R.y, v.z * R.z)) / LP["size"] + Vector(LP.get("ofs", (3.1, 7.3, 1.7))))
            p = c + Vector((v.x * R.x, v.y * R.y, v.z * R.z)) * k
            out = Vector((v.x / R.x, v.y / R.y, v.z / R.z)).normalized()
            d = (out * 0.6 + UP * 0.45 + rand_unit(rng) * 0.35).normalized()
            tg = C.get("tangent", 0.0)  # clipped topiary: cards lie along the shell surface, facing out
            if tg:
                dt = d - out * d.dot(out)
                if dt.length > 1e-4: d = d.lerp(dt.normalized(), tg).normalized()
            p = p - d * size * ps * 0.45
            nrm = orient_normal(rng, d, C.get("flat", 0.0))
            if tg: nrm = nrm.lerp(out, tg)
        s = size * ps * rng.uniform(0.85, 1.15)
        cl = pick()
        if C.get("ground") is not None:  # volume crowns: a card reaching below `ground` m is lifted until it clears
            dn = d.normalized(); nn = (nrm - dn * nrm.dot(dn)).normalized()
            u0, v0, u1, v1 = cl["rect"] if cl else (0.0, 0.0, 1.0, 1.0)
            w = nn.cross(dn) * s * 0.5 * (u1 - u0) / (v1 - v0); b0 = p - dn * s * 0.05; fv = nn * s * fold
            low = min(x.z for x in (b0 - w, b0 + w, b0 + dn * s - w, b0 + dn * s + w, b0 + fv, b0 + dn * s + fv))
            if low < C["ground"]: p = p + UP * (C["ground"] - low)
        card(bm, uvl, p, d, nrm, s, fold, cl)

def stub_axis(pts, radii, L):
    """stem_layout fixed stub_m: the axis cut L m from its base (the end point interpolated, tapered to TIP_R)."""
    P, R, acc = [pts[0]], [radii[0]], 0.0
    for i in range(1, len(pts)):
        s = (pts[i] - pts[i - 1]).length
        if acc + s >= L or i == len(pts) - 1:
            t = min(1.0, (L - acc) / max(s, 1e-9))
            P.append(pts[i - 1].lerp(pts[i], t)); R.append(min(TIP_R, radii[i - 1])); break
        P.append(pts[i]); R.append(radii[i]); acc += s
    return P, R

def ring_gaps(pts, radii, k):
    """CFG min_ring: inner rings closer than k x the radius to a neighbour, or folded back, left out (the end rings stay)"""
    ks = [0]
    for i in range(1, len(pts)):
        while len(ks) > 1 and ((pts[i] - pts[ks[-1]]).length < k * max(radii[i], radii[ks[-1]])
                               or (pts[i] - pts[ks[-1]]).dot(pts[ks[-1]] - pts[ks[-2]]) < 0): ks.pop()
        ks.append(i)
    return [pts[i] for i in ks], [radii[i] for i in ks]

HEAD_SEG = {}  # (seed, skeleton index) -> the ring before a head's point on the last near level built (crown head_exact)

def base_axis(pts, radii, ov):
    """Mesh-only axis of a child limb the base fix touched (the skeleton, cards and grandchildren stay put): ov["P"] puts
    the base on the parent's meshed axis (a limb floating off its branch), ov["rb"] narrows the base ring to rb and widens
    it back to the limb's own radius over a neck of BASE_NECK base radii (a limb as thick as its parent there, whose cone
    could only be closed by a flat disc)."""
    pts, radii = list(pts), list(radii)
    if ov.get("P") is not None: pts[0] = ov["P"].copy()
    rb = ov.get("rb")
    if rb is not None and rb < radii[0] and len(pts) > 1:
        e = pts[1] - pts[0]; L1 = e.length; s = min(0.5 * L1, BASE_NECK * radii[0])
        if s > 1e-4:
            pts.insert(1, pts[0] + e * (s / L1)); radii.insert(1, radii[0] + (radii[1] - radii[0]) * s / L1)
        radii[0] = rb
    return pts, radii

BASE_NECK = 3.0  # base fix: a narrowed base ring widens back to the limb's radius over this many limb radii
BASE_STEP = 0.85  # base fix: a flat cap's base ring narrows to BASE_STEP ** n x the limb radius on its n-th pass
BASE_ROUNDS = 4  # base fix: mesh -> clamp -> contacts passes at most (narrowest base 0.85 ** 4 = 0.52 x the limb)

def base_fix(branches, meshed, vspans, bad, over):
    """CFG base_fix (default on with base_clamp): per child base that base_cones.contacts flags on the clamped mesh, a
    mesh-only override for the next pass (see base_axis). Floating: the base goes onto the nearest point of its parent's
    meshed axis (the head of the parent's merge chain; without a recorded parent, the nearest other meshed tube). A base
    that already sits within half the parent radius of that axis is left alone (its gap comes from elsewhere). Flat cap:
    the base goes onto that axis too, and the base ring narrows by BASE_STEP on every pass the cap still shows (the
    parent tapered under the fork, a three-way fork of equal limbs). Returns the new override dict (== `over`: done)."""
    new = {k: dict(v) for k, v in over.items()}; idx = {id(b): i for i, b in enumerate(branches)}
    for c in bad:
        bi = next((i for i, v0, v1 in vspans if v0 <= c["vert"] < v1), None)
        if bi is None: continue
        b = branches[bi]; A = b.pts[0]; p = getattr(b, "par", None)
        while p is not None and getattr(p, "merged_into", None) is not None: p = p.merged_into
        pi = idx.get(id(p)) if p is not None else None
        if pi not in meshed:
            cand = [(axis_gap(A, *meshed[j]), j) for j in meshed if j != bi]
            if not cand: continue
            pi = min(cand)[1]
        dd, P, rp = nearest_on_axis(A, *meshed[pi])
        if not c["flat_cap"] and dd <= 0.5 * rp and bi not in over: continue  # base already on the parent axis: nothing to move
        ov = new.setdefault(bi, {}); ov["P"] = P.copy()
        if c["flat_cap"]:
            ov["n"] = ov.get("n", 0) + 1; ov["rb"] = max(TIP_R, b.radii[0] * BASE_STEP ** ov["n"])
    return new

def make_lod(name, seed, lod1, full_rings=frozenset(), base_over=None, base_round=0, lv=None):
    """full_rings: indices (in skeleton order) of tubes meshed with every ring in the lod1_subset LOD1 (set by the
    floating-bark retry below; empty on the first pass). base_over / base_round: the base fix's mesh-only overrides
    (skeleton index -> base_axis dict) and pass number (see base_fix; empty / 0 on the first pass).
    lv (--lods): one far level of LOD_LEVELS / CFG lods, built like the lod1_subset LOD1 from the same skeleton and card
    draws: every `rings`-th ring, `sides`, tubes deeper than `maxdepth` (or `drop` levels off the deepest, kept when the
    tree has fewer levels than that) or thinner at the base than `min_r` x the thickest stem not meshed (nor any branch
    on them); every card kept, `grow` x larger about its attach point, unfolded (the cull thins them by visibility).
    A rosette crown with lv segs: every frond kept, resampled to segs segments, `grow` x wider, folded by lv fold
    (default 0: unfolded), its base row lv base x as wide (default 1) (frond lod)."""
    base_over = base_over or {}
    MERGE_SKIPPED[0] = 0
    branches = build_skeleton(seed)
    if lv is not None: lod1 = True
    sub = (dict(keep=1.0, grow=lv.get("grow", 1.0), **({"segs": lv["segs"], "fold": lv.get("fold", 0.0), "base": lv.get("base", 1.0)} if lv.get("segs") else {}))
           if lv is not None else CFG.get("lod1_subset")) if lod1 else None
    if lod1 and not sub:
        for b in branches:
            keep = list(range(0, len(b.pts) - 1, 2)) + [len(b.pts) - 1]
            b.pts = [b.pts[k] for k in keep]; b.radii = [b.radii[k] for k in keep]
        deep = max(b.depth for b in branches)
        if CFG.get("lod1_mindepth") is not None and deep > CFG["lod1_mindepth"]:
            md = CFG["lod1_mindepth"]  # no twigs, every other branch of the level the LOD1 cards sit on
            branches = [b for b in branches if b.depth < md or getattr(b, "sides", None)] + \
                [b for b in branches if md <= b.depth < deep and not getattr(b, "sides", None)][::2]
        elif deep > 0:  # (a branchless palm keeps all its stems)
            branches = [b for b in branches if b.depth < deep] + [b for b in branches if b.depth == deep][::2]
    if CFG.get("merge"):  # each limb flows into its best-aligned last child: one tube, no tapered spike at the fork
        merge_continuations(branches, CFG["merge"])
        if CFG.get("sag"): sag_runs(branches, CFG["sag"])  # opt-in: before the K3 re-seat, so the pillar tops follow
    AVL = CFG.get("avoid") and CFG["avoid"].get("late_seat", True)
    def reseat(head):  # K3 props: re-seat the top on the host's final axis (the merge's round moves the joint)
        for x in branches:
            hb = getattr(x, "par", None)
            while head and hb is not None and getattr(hb, "merged_into", None) is not None: hb = hb.merged_into
            if getattr(x, "pillar", False) and hb is not None and len(hb.pts) > 1:
                i = min(range(len(hb.pts) - 1), key=lambda i: axis_gap(x.pts[0], hb.pts[i:i + 2], hb.radii[i:i + 2]))
                a, b2 = hb.pts[i], hb.pts[i + 1]; ab = b2 - a
                t = max(0.0, min(1.0, (x.pts[0] - a).dot(ab) / max(ab.length_squared, 1e-9)))
                seat = getattr(x, "seat", None)  # collar pillars: top on the axis, the collar rings follow the move
                rh = hb.radii[i] + (hb.radii[i + 1] - hb.radii[i]) * t if head else hb.radii[i]
                sk = (0.4 if seat is None else seat[0])
                if head: sk = max(sk, CFG["avoid"].get("seat_drop", 0.0))  # late seat: the top that far under the
                nw = a + ab * t - UP * (rh * sk)  # axis, a margin for the packed LOD1's chords between kept rings
                if getattr(x, "hang", False): dv = nw - x.pts[0]; x.pts = [q + dv for q in x.pts]  # hangs plumb from there
                elif seat is None: x.pts[0] = nw
                elif head:  # late seat: the collar (top ring to flare ring) moves rigidly, so the flare stays its
                    dv = nw - x.pts[0]; acc = [0.0]   # flare_at x r under the top; the shaft eases back below it
                    for k in range(1, len(x.pts)): acc.append(acc[-1] + (x.pts[k] - x.pts[k - 1]).length)
                    rg = min(getattr(x, "rigid", 0.0), seat[1] * 0.9)
                    for k in range(len(x.pts)):
                        if acc[k] >= seat[1]: break
                        x.pts[k] = x.pts[k] + dv * (1.0 if acc[k] <= rg else 1.0 - (acc[k] - rg) / (seat[1] - rg))
                else:
                    dv = nw - x.pts[0]; acc = 0.0
                    for k in range(len(x.pts)):
                        if k: acc += (x.pts[k] - x.pts[k - 1]).length
                        if acc >= seat[1]: break
                        x.pts[k] = x.pts[k] + dv * (1.0 - acc / seat[1])
    if CFG.get("merge") and not AVL: reseat(False)
    sm = CFG.get("smooth")
    if sm and (not lod1 or sub):  # after the skeleton: child bases and card roots stay where the seed put them
        for b in branches:
            if getattr(b, "merged_into", None) is not None: continue
            if b.depth <= sm.get("depth", 1) and len(b.pts) > 2 and not getattr(b, "sides", None):
                b.pts, b.radii = smooth_path(b.pts, b.radii, math.radians(sm.get("bend", 12)), sm.get("iters", 2))
    if CFG.get("taper"):  # every branch end narrows smoothly to TIP_R over its last 40%: no cut/capped ends
        for b in branches:
            if b.depth == 0 and (CFG.get("fork") or CFG.get("stem_dome")) and not getattr(b, "stem_cont", False):
                continue  # trunk ends inside its fork limbs / dome (stem_cont: it tapers as the limb it became)
            if getattr(b, "keep", False):  # explicit limb: keeps its end radius, gently rounded by the end cap
                continue
            seg = [(b.pts[i + 1] - b.pts[i]).length for i in range(len(b.pts) - 1)]
            L = sum(seg); cum = [0.0]
            for x in seg: cum.append(cum[-1] + x)
            # the taper starts beyond the last child fork, so a child's base never sticks out of a thinned parent
            f0 = 0.6
            chain, x = [], getattr(b, "cont", None)
            while x is not None: chain.append(x); x = getattr(x, "cont", None)
            heads = {b.depth + 1} | {x.depth + 1 for x in chain}
            for c in branches:
                if c.depth not in heads or c in chain: continue
                k = min(range(len(b.pts)), key=lambda i: (b.pts[i] - c.pts[0]).length)
                if (b.pts[k] - c.pts[0]).length < b.radii[k] + 0.1: f0 = max(f0, cum[k] / L + 0.08)
            f0 = min(f0, 0.9)
            tr = TIP_R
            BL = CFG.get("blunt")  # opt-in: the taper ends at a blunt stub radius by the chain's last member depth
            if BL and b.depth > 0:
                rl = BL["r"]; dl = (chain[-1] if chain else b).depth
                tr = max(TIP_R, min(rl[min(dl - 1, len(rl) - 1)], b.radii[-1]))
            for i in range(len(b.pts)):
                f = max(0.0, (cum[i] / L - f0) / (1 - f0)) ** 1.5
                b.radii[i] = b.radii[i] * (1 - f) + tr * f
    KC = CFG.get("kid_cap")  # opt-in dict(k=0.8, depth=2): a child (depth >= `depth`) whose base sits on a tube that the
    if KC:  # merge blend / end taper thinned below it is scaled down to k x that tube's radius there, its whole length
        kk, kd, ncap = KC.get("k", 0.8), KC.get("depth", 2), 0  # (BanyanGrove v3: shoots 5-6 cm on limb tips 4 cm thick)
        live = [b for b in branches if getattr(b, "merged_into", None) is None and not getattr(b, "prop", False) and len(b.pts) > 1]
        for c in sorted(live, key=lambda x: x.depth):  # hosts first: a capped shoot's own shoots cap against it
            if c.depth < kd: continue
            best = None
            for h in live:
                if h is c or h.depth >= c.depth: continue
                for i in range(len(h.pts) - 1):
                    a, e = h.pts[i], h.pts[i + 1] - h.pts[i]; ll = e.length_squared
                    t = 0.0 if ll < 1e-12 else max(0.0, min(1.0, (c.pts[0] - a).dot(e) / ll))
                    rh = h.radii[i] + (h.radii[i + 1] - h.radii[i]) * t; g = (c.pts[0] - (a + e * t)).length - rh
                    if best is None or g < best[0]: best = (g, rh)
            if best is None or best[0] > 0.05: continue  # base not on a tube
            r0 = max(c.radii[:2]); lim = kk * best[1]
            if r0 > lim > 0: c.radii = [r * lim / r0 for r in c.radii]; ncap += 1
        if ncap: print("STAT", name, "kid_cap shoots thinned", ncap)
    if AVL:  # CFG avoid (late_seat): the K3 tops re-seat on the meshed chain head's FINAL axis and radius, after the
        reseat(True)  # merge, sag, smooth and taper (seated before the smooth, a corner-cut limb left tops 2-7 cm out on top)
    for x in branches:  # opt-in hard floor (K3 hang + hard): a curtain moved down by its slide / re-seat is shortened from
        fl = getattr(x, "floor", None)  # its top, so no tip ends under the floor (Banyan v3: tips 1.3-2.0 m shipped
        if fl is None or len(x.pts) < 2: continue  # hovered over the grass); its points squeeze toward the top
        top, lo = x.pts[0].z, min(q.z for q in x.pts)
        if lo < fl and top > fl + 1e-3:
            sq = (top - fl) / max(top - lo, 1e-9); x.pts = [Vector((q.x, q.y, top - (top - q.z) * sq)) for q in x.pts]
    if CFG.get("declip"):  # opt-in: limbs that clash (bark through bark) are tilted apart about their bases, see CFG["declip"]["script"]
        if "mod" not in DECLIP_STATS:  # loaded once: its cache replays the same moves for every LOD
            import importlib.util as _ilu
            _sp = _ilu.spec_from_file_location("declip_mod", CFG["declip"]["script"]); _dmod = _ilu.module_from_spec(_sp); _sp.loader.exec_module(_dmod)
            DECLIP_STATS["mod"] = _dmod
        DECLIP_STATS[name] = DECLIP_STATS["mod"].declip(branches, low_cut(branches), CFG, ("declip", NAME, seed), NAME)
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap"); bm.loops.layers.uv.new(lightmap_uv.LAYER)
    deep = max(b.depth for b in branches)
    S0, S1 = CFG.get("sides", (7, 5, 4)), CFG.get("lod1_sides", (5, 4, 3))
    skip = set()  # lv: tubes not meshed in this far level (too deep or too thin), and every branch rooted on one
    if lv is not None:
        md = lv.get("maxdepth")
        if md is None and lv.get("drop") and deep - lv["drop"] >= 1: md = deep - lv["drop"]
        rmin = lv.get("min_r", 0.0) * max(b.radii[0] for b in branches if b.depth == 0)
        # lv props (opt-in): K3 pillar roots that reach the ground (not the hanging curtains) stay at any depth / radius,
        # even when their host limb is dropped: they stand on the ground (Banyan: without them the far level lost every
        # pillar, hole p95 2 m)
        pil = lambda b: lv.get("props") and getattr(b, "pillar", False) and not getattr(b, "hang", False)
        kept = set()  # lv keep (opt-in): branches named by their tip
        for q in map(Vector, lv.get("keep", ())):
            bi = min(range(len(branches)), key=lambda i: (branches[i].pts[-1] - q).length)
            if (branches[bi].pts[-1] - q).length > 0.5: raise SystemExit(f"lods keep: no branch tip within 0.5 m of {tuple(q)}")
            kept.add(bi)
        for bi, b in enumerate(branches):
            p = getattr(b, "par", None)
            if bi not in kept and not pil(b) and ((md is not None and b.depth > md) or (b.depth > 0 and b.radii[0] < rmin) or
                               (p is not None and any(branches[j] is p for j in skip))):
                skip.add(bi)
    spans = []  # (skeleton index, first bark face, end) per meshed tube
    vspans = []  # (skeleton index, first vertex, end) per meshed tube (base fix)
    HX = lv is not None and CFG["crown"].get("head_exact"); tips = []  # opt-in (header)
    meshed = {}  # skeleton index -> (pts, radii) of the axis actually meshed (LOD1: thinned; base fix: base_axis)
    cut = low_cut(branches)  # low_tips: bare ground limbs are not meshed
    for bi, b in enumerate(branches):
        if getattr(b, "merged_into", None) is not None or bi in cut or bi in skip: continue  # merged: its axis is the tail of its parent's tube
        St = lv["sides"] if lv is not None else S1 if lod1 else S0
        if getattr(b, "sides", None): sides = b.sides
        elif lv is None and getattr(b, "lsides", None): sides = b.lsides[1 if lod1 else 0]
        elif b.depth == 0: sides = St[0]
        elif b.depth < deep or deep == 1: sides = St[1]
        else: sides = St[2]
        full = (b.pts, b.radii)
        if lv is not None and lv.get("flare") is False: b.noflare = True  # opt-in (lods flare=False): no flare rings
        if lv is not None and lv.get("stem_r") and b.depth == 0:  # opt-in (lods stem_r): far stems k x thicker (mesh only)
            b.radii = [r * lv["stem_r"] for r in b.radii]
        kr = lv is None and getattr(b, "keep_rings", False)  # opt-in (levels keep_rings, flared collars): LOD1 keeps all
        # kr "bends" (stem_cont chains of keep_rings limbs): LOD1 keeps every ring where the axis turns > 8 deg and every
        # other one along the straight runs (the stem), so the limb part keeps its round elbows at fewer rings
        if sub and len(b.pts) > 2 and bi not in full_rings and (not kr or kr == "bends"):  # every other (lv: every `rings`-th) ring; the cards stay rooted on the full axis
            ks = list(range(0, len(b.pts) - 1, lv.get("rings", 2) if lv is not None else (getattr(b, "stride", None) or 2))) + [len(b.pts) - 1]
            if kr == "bends":
                ks = [0]
                for i in range(1, len(b.pts) - 1):
                    u, w = b.pts[i] - b.pts[i - 1], b.pts[i + 1] - b.pts[i]
                    if i - ks[-1] >= 2 or (u.length > 1e-6 and w.length > 1e-6 and u.angle(w) > math.radians(8)): ks.append(i)
                ks.append(len(b.pts) - 1)
            kf = lv.get("keep_frac") if lv is not None else None
            if kf and b.depth == 0:  # far level: keep the trunk ring where the packer's bark `upper` column starts (a face
                # takes it when its centre is above keep_frac x the top ring), so the crownshaft / boot band spans what LOD0's does
                thr = kf * max(p.z for p in b.pts)
                k = next((i for i in range(len(b.pts) - 1) if (b.pts[i].z + b.pts[i + 1].z) / 2 > thr), None)
                if k is not None: ks = sorted(set(ks) | {k})
            if getattr(b, "ring_keep", None): ks = sorted(set(ks) | {i for i, p in enumerate(b.pts) if any((p - q).length < 1e-4 for q in b.ring_keep)})
            b.pts = [b.pts[k] for k in ks]; b.radii = [b.radii[k] for k in ks]
        if getattr(b, "collar", None): b.pts, b.radii = collar_axis(b, b.collar)  # opt-in collar (mesh only)
        if getattr(b, "bflare", None): b.pts, b.radii = base_flare_axis(b, b.bflare)  # opt-in flared socket (mesh only)
        if bi in base_over: b.pts, b.radii = base_axis(b.pts, b.radii, base_over[bi])  # base fix (mesh only)
        carrier = (list(b.pts), list(b.radii))  # the axis the cards snap to (snap_cards_to_bark)
        if getattr(b, "stub", None) is not None: b.pts, b.radii = stub_axis(b.pts, b.radii, b.stub)  # opt-in (mesh only)
        hc = CFG["crown"].get("head_cone")  # opt-in (header), mesh only
        if hc and any((b.pts[-1] - x.pts[-1]).length < 1e-3 for x in terminal_ends(branches)):
            P2, R2 = HEAD_SEG[seed, bi] if HX else (b.pts[-2], b.radii[-2])  # head_exact: the shipped near level's own last segment
            if lv is None: HEAD_SEG[seed, bi] = (P2.copy(), R2)
            sl = (b.pts[-1] - P2).length; c = min(hc, 0.7 * sl); f = c / sl; b.cap_h = c; b.cap_d = (b.pts[-1] - P2) / sl if HX else None
            b.pts = list(b.pts[:-1]) + [b.pts[-1].lerp(P2, f)]; b.radii = list(b.radii[:-1]) + [b.radii[-1] + (R2 - b.radii[-1]) * f]
        mr = CFG.get("min_ring", 0.75 if CFG["crown"].get("head_exact") else 0) if lv is not None else 0
        if mr: b.pts, b.radii = ring_gaps(b.pts, b.radii, mr)
        f0 = len(bm.faces); v0 = len(bm.verts)
        apex = tube(bm, b, sides, CFG.get("lobe", 0.16), CFG.get("caps", False), lv.get("phase", 0.0) if lv is not None else 0.0, far=lv is not None)  # lobe: trunk cross-section wobble (lumpy base)
        if HX and apex is not None: tips.append(apex)
        if getattr(b, "bflare", None) and getattr(b, "bflare_prof", None): flare_stretch(bm, v0, b.bflare_prof)  # along
        # (a stub keeps its whole axis here: its cards sit exactly where the meshed cane would have put them)
        spans.append((bi, f0, len(bm.faces))); meshed[bi] = carrier
        vspans.append((bi, v0, len(bm.verts)))
        b.pts, b.radii = full
    if sub and len(full_rings) < len(spans):
        # dropping every other ring cuts curved axes into chords; a child whose base sat on the curve can end up beside
        # the thinned parent tube (floating bark). Mesh those parents with every ring and build this LOD again.
        fl = floating_islands(bm); add = set()
        for isl in fl:
            bi = next(i for i, a, e in spans if a <= isl["faces"][0] < e); p0 = branches[bi].pts[0]
            others = [(axis_gap(p0, branches[j].pts, branches[j].radii), j) for j, _, _ in spans if j != bi]
            if others: add.add(min(others)[1])
        if add - full_rings:
            bm.free(); bpy.data.meshes.remove(me)
            return make_lod(name, seed, lod1, full_rings | add, base_over, base_round, lv)
    if CFG.get("base_clamp", True):
        base_cones.TARGET = (CFG["base_target_mm"] / 1000.0) if CFG.get("base_target_mm") is not None else BASE_TARGET0  # opt-in (header)
        nclamp = base_cones.clamp(bm, tips=set(tips))
        if CFG.get("base_fix", True):  # limbs floating off their branch / flat-capped bases: fix the axis, mesh again
            bad = [c for c in base_cones.contacts(bm, k=1.0 / base_cones.SHIP_SCALE) if c["floating"] or c["flat_cap"]]
            new = base_fix(branches, meshed, vspans, bad, base_over) if bad and base_round < BASE_ROUNDS else base_over
            if new != base_over:
                bm.free(); bpy.data.meshes.remove(me)
                return make_lod(name, seed, lod1, full_rings, new, base_round + 1, lv)
            if base_over or bad:
                print("STAT", name, "base fix moved", sum(1 for v in base_over.values() if v.get("P") is not None),
                      "narrowed", sum(1 for v in base_over.values() if v.get("rb") is not None), "passes", base_round,
                      "left", [(c["child"], "float" if c["floating"] else "cap", c["gap_mm"] if c["floating"] else c["cap_out_mm"]) for c in bad])
        if nclamp: print("STAT", name, "base cones clamped", nclamp)
    FULL_RINGS[name] = len(full_rings); SKIPS[name] = MERGE_SKIPPED[0]; MESHED[name] = meshed
    C = CFG["crown"]
    if sub:  # same count, size and draws as LOD0; sprig_crown builds a subset, larger, unfolded
        cards = crown(bm, uvl, branches, random.Random(seed + 11), C["count"], C.get("size", 1.0), 0.0, False, sub)
    else:
        cards = crown(bm, uvl, branches, random.Random(seed + 11),
              int(C["count"] * (CFG.get("lod1_cards", 0.6) if lod1 else 1.0)),
              C.get("size", 1.0) * (CFG.get("lod1_size", 1.35) if lod1 else 1.0), 0.0 if lod1 else C.get("fold", 0.0), lod1)
    if cards:  # every painted twig base on the bark that is actually meshed (LOD1: the thinned tubes that ship)
        SNAPPED[name] = snap_cards_to_bark(bm, branches, cards, meshed)
    if cards and C.get("unstack") is not None:  # opt-in crown unstack (header): coincident cards / parallel stacks rolled on the final cards
        st = roll_cards(bm, cards, C["unstack"], C["unstack"].get("tilt", C.get("roll_tilt")), C.get("ground", 0.0) or 0.0,
                        record=UNSTACK_ROLLS if (lod1 and lv is None) else None,
                        replay=UNSTACK_ROLLS if (lv is not None and UNSTACK_ROLLS) else None)
        print("STAT", name, "unstack", json.dumps(st))
    if CFG.get("bloom"):  # opt-in: 3D flowers of a _Bloom version (tree_flowers.py)
        nf = tree_flowers.add(bm, uvl, branches, CFG["bloom"], json.load(open(TEX + f"{TEXN}_Leaves_Cards.json"))["cells"], tube,
                              int(name.rsplit("_LOD", 1)[1]), C.get("minz", 0.0))
        print("STAT", name, "bloom faces", nf)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    cylinder_uvs(ob)
    M = CFG.get("bark_macro")
    if M:  # low-frequency value variation on the bark (vertex colour), white on the leaves
        ca = me.color_attributes.new("Col", 'BYTE_COLOR', 'CORNER')
        for p in me.polygons:
            for li, vi in zip(p.loop_indices, p.vertices):
                if p.material_index == 0:
                    q = me.vertices[vi].co / M["scale"]
                    n = noise.noise(q) * 0.65 + noise.noise(q * 2.7 + Vector((5.2, 1.3, 7.7))) * 0.35
                    v = max(0.0, min(1.0, 1.0 - M["amount"] * (0.5 + 0.5 * n)))
                    ca.data[li].color = (v, v * 1.01, v * 0.97, 1.0)
                else:
                    ca.data[li].color = (1.0, 1.0, 1.0, 1.0)
    SKELETONS[name] = (branches, cards or [])
    ob.data.materials.append(mat_bark); ob.data.materials.append(mat_leaf)
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    print("STAT", name, "lightmap", lightmap_uv.repack(ob, bark=CFG.get("lightmap_bark", 5.0), check=False))
    me.uv_layers.active = me.uv_layers["UVMap"]
    for p in me.polygons: p.use_smooth = p.material_index == 0
    ob.select_set(False); return ob

def pick_seed():
    best = None
    for sd in range(1, 60):
        br = build_skeleton(sd)
        deep = max(b.depth for b in br)
        tips = [b.pts[-1] for b in br if b.depth == deep]
        xs = [t.x for t in tips]; ys = [t.y for t in tips]; zs = [t.z for t in tips]
        cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
        w = (max(xs) - min(xs) + max(ys) - min(ys)) / 2
        lowest = min((p.z for b in br if b.depth >= 1 for p in b.pts), default=0.0)
        score = math.hypot(cx, cy) + abs(w - CFG["width"] * 0.8) * 0.5 + abs(max(zs) - CFG["height"] * 0.92) + max(0, -lowest) * 5
        if best is None or score < best[0]: best = (score, sd)
    return best[1]

# --------------------------------------------------------------------------- materials
bpy.ops.wm.read_factory_settings(use_empty=True)
def img(n, cs='sRGB'):
    i = bpy.data.images.load(TEX + n); i.colorspace_settings.name = cs; return i
mat_bark = bpy.data.materials.new(f"{BARKN}_Bark"); mat_bark.use_nodes = True
nt = mat_bark.node_tree; bsdf = nt.nodes["Principled BSDF"]
t = nt.nodes.new("ShaderNodeTexImage"); t.image = img(f"{BARKN}_Bark_Albedo.png")
if CFG.get("bark_macro"):  # preview the vertex-colour macro variation the Unity bark shader multiplies in
    vc = nt.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Col"
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs["Factor"].default_value = 1.0
    sock = lambda socks, n: next(x for x in socks if x.name == n and x.type == 'RGBA')  # Mix has float/vector/colour twins
    nt.links.new(t.outputs[0], sock(mx.inputs, "A")); nt.links.new(vc.outputs[0], sock(mx.inputs, "B"))
    nt.links.new(sock(mx.outputs, "Result"), bsdf.inputs["Base Color"])
else:
    nt.links.new(t.outputs[0], bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = 0.85
nm = nt.nodes.new("ShaderNodeNormalMap"); tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = img(f"{BARKN}_Bark_Normal.png", 'Non-Color')
nt.links.new(tn.outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], bsdf.inputs["Normal"])
mat_leaf = bpy.data.materials.new(f"{TEXN}_Leaves"); mat_leaf.use_nodes = True
nt = mat_leaf.node_tree; bsdf = nt.nodes["Principled BSDF"]
t = nt.nodes.new("ShaderNodeTexImage"); t.image = img(f"{TEXN}_Leaves_RGBA.png")
nt.links.new(t.outputs[0], bsdf.inputs["Base Color"]); nt.links.new(t.outputs[1], bsdf.inputs["Alpha"])
bsdf.inputs["Roughness"].default_value = 0.6; mat_leaf.use_backface_culling = False
if CFG.get("leaf_cluster"):  # matte foliage: no specular sheen or rim
    bsdf.inputs["Roughness"].default_value = 1.0; bsdf.inputs["Specular IOR Level"].default_value = 0.0

SKELETONS = {}
DECLIP_STATS = {}  # per LOD name: declip result (CFG declip)
FULL_RINGS, SKIPS = {}, {}  # per LOD name: tubes kept at every ring (LOD1 retry), merges skipped
MESHED, SNAPPED = {}, {}  # per LOD name: meshed axis per tube; shifts of the cards moved onto the meshed bark
SEED = CFG["seed"] or pick_seed()
tree_uv.OFFSET_SEED = SEED if CFG.get("bark_tile_min") is not None else None
# Default: one LOD0 mesh named <Species>_Tree. LOD1 (fewer sides, half the deepest twigs, 35 % larger
# cards, 60 % of the count, no fold) only with --lod1, for very large worlds. --lods (with --lod1): the far levels
# <Species>_Tree_LOD2, _LOD3 (CFG lods, default LOD_LEVELS) for a LODGroup whose LOD0 is the culled LOD1; their
# leaf normals use the LOD1 crown proxy so all levels shade alike.
lod0 = make_lod(f"{NAME}_Tree" + ("_LOD0" if LOD1 else ""), SEED, False)
LODS = [lod0] + ([make_lod(f"{NAME}_Tree_LOD1", SEED, True)] if LOD1 else [])
if LOD1 and LODS_ON:
    LODS += [make_lod(f"{NAME}_Tree_LOD{2 + i}", SEED, True, lv=L) for i, L in enumerate(CFG.get("lods", LOD_LEVELS))]

def tris(o, mi=None): return sum(len(p.vertices) - 2 for p in o.data.polygons if mi is None or p.material_index == mi)
def bounds(o):
    vs = [v.co for v in o.data.vertices]
    return [round(min(v[i] for v in vs), 2) for i in range(3)], [round(max(v[i] for v in vs), 2) for i in range(3)]
def coplanar_pairs(obj, eps=1e-4):  # faces not above ground (flare skirt walls and discs) are never seen: not counted
    me = obj.data; hits = 0
    faces = [(p.normal.normalized(), p.center.copy(), [me.vertices[i].co.copy() for i in p.vertices]) for p in me.polygons
             if p.material_index == 0 and max(me.vertices[i].co.z for i in p.vertices) > 1e-6]
    for (n1, c1, v1), (n2, c2, v2) in itertools.combinations(faces, 2):
        if abs(n1.dot(n2)) < 0.999 or abs(n1.dot(c2 - c1)) > eps: continue
        u = n1.orthogonal().normalized(); w = n1.cross(u)
        a = [(p.dot(u), p.dot(w)) for p in v1]; b = [(p.dot(u), p.dot(w)) for p in v2]
        tol = 1e-3
        if (max(x for x, _ in a) < min(x for x, _ in b) + tol or min(x for x, _ in a) > max(x for x, _ in b) - tol or
            max(y for _, y in a) < min(y for _, y in b) + tol or min(y for _, y in a) > max(y for _, y in b) - tol): continue
        hits += 1
    return hits
print("STAT", NAME, "seed", SEED)
for _n, _d in DECLIP_STATS.items():
    if _n != "mod": print("STAT", _n, "declip", _d)
if CFG.get("avoid"): print("STAT avoid", dict(AVOID_STATS))  # the last skeleton built (every LOD redraws the same one)
for o in LODS:
    print("STAT", o.name, "tris", tris(o), "bark", tris(o, 0), "leaf", tris(o, 1), "bounds", bounds(o))
print("STAT coplanar-overlapping bark pairs LOD0:", coplanar_pairs(lod0))
def attach_report(o):
    """Measured on the final mesh: each card's attach point (its atlas stem base mapped through the card's own
    vertices) against the nearest axis of the bark actually meshed in this LOD (LOD1: the thinned tubes that ship) and
    that tube's radius there; out_of_tolerance = farther than the radius (bare_limbs.py would see a floating spray)."""
    branches, cards = SKELETONS[o.name]
    if not cards: return None
    vs = o.data.vertices; axes = list(MESHED[o.name].values()); dist, bad = [], 0
    for first, grid, (au, av), _, _ in cards:
        A = card_attach_point({g: vs[first + k].co for k, g in enumerate(grid)}, grid, au, av)
        dd, _, r = min((nearest_on_axis(A, *ax) for ax in axes), key=lambda x: x[0])
        dist.append(dd); bad += dd > max(r, 1e-4)
    tips = [b for b in terminal_ends(branches) if b.pts[-1].z >= CFG["crown"].get("minz", 0.0) * 0.8]
    rooted = {id(c[3]) for c in cards if c[4] >= 0.95}
    return dict(cards=len(cards), attach_max_mm=round(max(dist) * 1000, 3),
                attach_median_mm=round(statistics.median(dist) * 1000, 3), out_of_tolerance=bad,
                tips=len(tips), tips_uncovered=sum(id(b) not in rooted for b in tips))

def limb_report(o):
    branches, _ = SKELETONS[o.name]
    L = lambda b: sum((b.pts[i + 1] - b.pts[i]).length for i in range(len(b.pts) - 1))
    by = {}
    for b in branches: by.setdefault(b.depth, []).append(L(b))
    leaf = [v.co for p in o.data.polygons if p.material_index == 1 for v in (o.data.vertices[i] for i in p.vertices)]
    return dict(mean_len_by_depth={d: round(sum(v) / len(v), 2) for d, v in sorted(by.items())},
                crown_radius=round(max((c.x * c.x + c.y * c.y) ** 0.5 for c in leaf), 2) if leaf else None)
def tip_face_report(o):
    import statistics
    branches, _ = SKELETONS[o.name]
    leaf = [p.area for p in o.data.polygons if p.material_index == 1]
    med = statistics.median(leaf)
    open_edges = sum(1 for e in o.data.edges if e.is_loose is False and
                     all(o.data.vertices[v].co.z > 0.01 for v in e.vertices)) if False else None
    import bmesh as _bm
    bm = _bm.new(); bm.from_mesh(o.data)
    open_rings = sum(1 for e in bm.edges if e.is_boundary and all(f.material_index == 0 for f in e.link_faces)
                     and min(v.co.z for v in e.verts) > 0.01)
    bm.free()
    return dict(open_bark_edges_above_ground=open_rings, ends_radius_over_5mm=sum(1 for b in branches if b.radii[-1] > 0.005),
                max_end_radius_mm=round(1000 * max(b.radii[-1] for b in branches), 1),
                leaf_faces_over_4x_median_area=sum(1 for a in leaf if a > 4 * med))
for o in LODS:
    print("STAT", o.name, "tips/faces", tip_face_report(o))
print("STAT", lod0.name, "limbs", limb_report(lod0))
for o in LODS:
    print("STAT", o.name, "bark stretch (min, median, max, max/min)", stretch_stats(o),
          "attach", o.name.rsplit("_", 1)[-1] if "_LOD" in o.name else "LOD0", attach_report(o))
    if SNAPPED.get(o.name):
        sh = sorted(SNAPPED[o.name])
        print("STAT", o.name, "cards moved onto the meshed bark:", len(sh), "median cm", round(100 * sh[len(sh) // 2], 1),
              "max cm", round(100 * sh[-1], 1))
for o in LODS:
    before = leaf_normal_spread(o)
    LN = CFG.get("leaf_normals")  # opt-in (header)
    if LN:
        dn = [point_at(b, 1.0) for b in terminal_ends(SKELETONS[o.name][0]) if b.pts[-1].z >= CFG["crown"].get("minz", 0.0) * 0.8]
        dims = own_leaf_normals(o, LN["mode"], [Vector(LN["centre"])] if LN.get("centre") else [p - d * LN.get("drop", 0.0) for p, _, d in dn], LN.get("up", 0.6), LN.get("floor", 0.05),
                               [json.load(open(TEX + f"{TEXN}_Leaves_Cards.json"))["cells"][i]["rect"] for i in LN.get("own", ())], LN.get("own_up", 0.35))
    else: dims = transfer_crown_normals(o, CFG["proxy"], cluster=CFG.get("leaf_cluster"), crown_mix=CFG.get("leaf_crown_mix", 0.35),
                                  ref=LODS[1] if o.name[-1:] in "23456789" and "_LOD" in o.name else None)
    print("STAT", o.name, "proxy", CFG["proxy"], dims, "leaf normal |dot| before", before, "after", leaf_normal_spread(o))
for o in LODS:  # bark islands not connected to the ground-rooted bark (buried base cones count as connected)
    print("STAT", o.name, "floating_bark_components", *floating_bark_components(o))
    if SKIPS.get(o.name): print("STAT", o.name, "merges skipped (stub carries another child):", SKIPS[o.name])
    if FULL_RINGS.get(o.name): print("STAT", o.name, "tubes kept at every ring (thinned tube left bark floating):", FULL_RINGS[o.name])
if CFG.get("sink"):  # opt-in (header: sink): the whole tree, every LOD, lowered sink m (planted on uneven ground)
    from mathutils import Matrix
    for o in LODS: o.data.transform(Matrix.Translation((0.0, 0.0, -CFG["sink"]))); o.data.update()
    print("STAT sink", CFG["sink"], "m: lowest point", round(min(min(v.co.z for v in o.data.vertices) for o in LODS), 3))

bpy.ops.object.select_all(action='DESELECT')
for o in LODS: o.select_set(True)
bpy.ops.export_scene.fbx(filepath=OUT + f"{NAME}_Tree.fbx", use_selection=True, apply_scale_options='FBX_SCALE_UNITS',
    axis_forward='-Z', axis_up='Y', bake_space_transform=True, mesh_smooth_type='OFF', path_mode='STRIP',
    use_mesh_modifiers=True, add_leaf_bones=False, object_types={'MESH'})
bpy.ops.wm.save_as_mainfile(filepath=SRC + f"{NAME}_Tree.blend", relative_remap=False)  # absolute texture paths: the .blend can be copied (stage -> final) without losing them

if QA:  # internal check only
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True
    sc.cycles.transparent_max_bounces = 128  # stacked alpha cards: the default 8 renders black leaf patches
    sc.render.resolution_x, sc.render.resolution_y = 720, 900
    world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.58, 0.62, 1)
    sun_d = bpy.data.lights.new("sun", 'SUN'); sun_d.energy = 3; sun = bpy.data.objects.new("sun", sun_d); sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(50), 0, math.radians(35))
    for o in LODS[1:]: o.hide_render = True
    H = max(v.co.z for v in lod0.data.vertices)
    cam_d = bpy.data.cameras.new("c"); cam_d.lens = 35; cam = bpy.data.objects.new("c", cam_d); sc.collection.objects.link(cam); sc.camera = cam
    cam.location = (0, -H * 2.0, 1.6); cam.rotation_euler = (Vector((0, 0, H * 0.5)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = QA; bpy.ops.render.render(write_still=True)
print("FAMILY_OK", NAME)
