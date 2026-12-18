// De 80 arterna i Frostline Angler (1.1: +20 i Ishavsfjorden, z7–z9). En rad per art:
//   id | svenska | engelska | zon | form | storlek | sällsynthet | kg min | kg max | beteende | bete | natt
// zon: z1 Grundet, z2 Vassen, z3 Djupet, z4 Silverviken (Norrsjön), z5 Kallkällan, z6 Avgrunden (Djupsjön),
//      z7 Fjordmynningen, z8 Tångskogen, z9 Ishavsdjupet (Ishavsfjorden, 1.1)
// form = kroppsformen som grafiken ritar (perch roach pike bream trout burbot eel sculpin minnow zander grayling
//        whitefish char salmon, 1.1: cod flat shark lump wolf), storlek = S (16×8) M (24×10) L (32×12) XL (40×16) i spelpixlar.
// sällsynthet 1–5 (5 = sägenfisk), beteende = hur fisken drar i spänningsspelet (lugn ryck tung snabb vild),
// bete = lägsta bete som fungerar (1 mask, 2 räka, 3 blänke, 4 glimmerjigg, 5 norrskensfluga, 6 sillbit),
// natt: '' = alltid, n = bara på kvällen (18–06), a = bara när norrskenet brinner, v = bara på våren (mars–april, 1.2).
// manad (1.2, s5): månadens sägenfisk nappar bara den månaden (1–12), varje år.
const RADER = `
abborre|Abborre|Perch|z1|perch|M|1|0.1|0.9|ryck|1|
mort|Mört|Roach|z1|roach|S|1|0.05|0.4|lugn|1|
benloja|Benlöja|Bleak|z1|minnow|S|1|0.02|0.08|snabb|1|
sarv|Sarv|Rudd|z1|roach|S|1|0.1|0.6|lugn|1|
gers|Gärs|Ruffe|z1|perch|S|1|0.02|0.12|ryck|1|
elritsa|Elritsa|Minnow|z1|minnow|S|1|0.01|0.04|snabb|1|
simpa|Stensimpa|Bullhead|z1|sculpin|S|2|0.02|0.1|ryck|1|
sutare|Sutare|Tench|z1|bream|M|2|0.4|2.5|tung|2|
ruda|Ruda|Crucian Carp|z1|bream|M|2|0.2|1.5|lugn|2|
id|Id|Ide|z1|roach|M|2|0.5|3|ryck|2|
guldabborre|Guldabborre|Golden Perch|z1|perch|M|3|0.5|1.6|vild|3|
solmort|Solmört|Sun Roach|z1|roach|S|3|0.2|0.6|snabb|3|
gadda|Gädda|Pike|z2|pike|L|2|1|8|tung|2|
braxen|Braxen|Bream|z2|bream|L|1|0.5|4|lugn|1|
faren|Faren|Blue Bream|z2|bream|M|1|0.2|1|lugn|1|
asp|Asp|Asp|z2|trout|L|2|1|6|snabb|2|
vimma|Vimma|Vimba|z2|roach|M|2|0.3|1.2|ryck|2|
lake|Lake|Burbot|z2|burbot|L|2|0.5|3|tung|2|n
nissoga|Nissöga|Spined Loach|z2|eel|S|2|0.01|0.03|snabb|1|
gronling|Grönling|Stone Loach|z2|minnow|S|1|0.01|0.04|snabb|1|
vassgadda|Vassgädda|Reed Pike|z2|pike|L|3|3|10|vild|3|
kungsbraxen|Kungsbraxen|King Bream|z2|bream|L|3|2|6|tung|3|
mossmort|Mossmört|Moss Roach|z2|roach|S|3|0.2|0.7|lugn|3|
gos|Gös|Zander|z3|zander|L|2|1|7|ryck|2|
sik|Sik|Whitefish|z3|whitefish|M|1|0.3|2|lugn|1|
sikloja|Siklöja|Vendace|z3|minnow|S|1|0.05|0.2|snabb|1|
roding|Röding|Arctic Char|z3|char|M|2|0.5|4|snabb|2|
oring|Öring|Brown Trout|z3|trout|L|2|0.5|6|vild|2|
harr|Harr|Grayling|z3|grayling|M|2|0.3|1.5|ryck|2|
hornsimpa|Hornsimpa|Fourhorn Sculpin|z3|sculpin|S|2|0.05|0.25|ryck|1|
storlake|Storlake|Great Burbot|z3|burbot|XL|3|3|12|tung|3|n
djuproding|Lyktröding|Lantern Char|z3|char|M|3|1|5|vild|3|n
jarngos|Järngös|Iron Zander|z3|zander|L|3|3|12|tung|3|
morkersik|Mörkersik|Gloom Whitefish|z3|whitefish|M|3|1|3|snabb|3|
lax|Lax|Salmon|z4|salmon|XL|2|2|12|vild|2|
nors|Nors|Smelt|z4|minnow|S|1|0.02|0.1|snabb|1|
silveroring|Silveröring|Silver Trout|z4|trout|L|3|2|8|vild|3|
frostsik|Frostsik|Frost Whitefish|z4|whitefish|M|3|0.5|3|lugn|3|
stjarnmort|Stjärnmört|Star Roach|z4|roach|S|3|0.2|0.6|snabb|3|n
norrskensroding|Norrskensröding|Aurora Char|z4|char|M|4|1|5|vild|4|a
manabborre|Månabborre|Moon Perch|z4|perch|M|4|0.5|2|ryck|4|a
isogat|Isögat|Ice-Eye|z4|whitefish|L|4|2|7|tung|4|a
glimmerlax|Glimmerlax|Glimmer Salmon|z4|salmon|XL|4|4|14|vild|4|a
polarlake|Polarlake|Polar Burbot|z4|burbot|L|4|2|9|tung|4|a
silvergadda|Silvergäddan|The Silver Pike|z4|pike|XL|5|6|18|vild|5|a
kristallsik|Kristallsik|Crystal Whitefish|z5|whitefish|M|3|0.5|3|lugn|3|
blaharr|Blåharr|Blue Grayling|z5|grayling|M|3|0.4|2|ryck|3|
kallroding|Källröding|Spring Char|z5|char|M|2|0.5|4|snabb|2|
snoelritsa|Snöelritsa|Snow Minnow|z5|minnow|S|2|0.01|0.05|snabb|2|
rimabborre|Rimabborre|Rime Perch|z5|perch|M|2|0.3|1.5|ryck|2|
isgos|Isgös|Ice Zander|z5|zander|L|3|2|9|tung|3|
glaciarlax|Glaciärlax|Glacier Salmon|z5|salmon|XL|4|4|15|vild|4|
koldal|Köldål|Frost Eel|z5|eel|L|4|1|5|vild|4|n
lyktfisk|Lyktfisk|Lanternfish|z6|minnow|S|3|0.05|0.3|snabb|3|n
djupal|Djupål|Abyss Eel|z6|eel|L|3|1|6|vild|3|
skuggoring|Skuggöring|Shadow Trout|z6|trout|L|3|2|8|vild|3|
spokmort|Spökmört|Ghost Roach|z6|roach|S|3|0.2|0.8|snabb|3|n
fossilsik|Fossilsik|Fossil Whitefish|z6|whitefish|M|4|1|4|tung|4|
urgadda|Urgädda|Elder Pike|z6|pike|XL|4|5|16|vild|4|
djupkungen|Djupkungen|The Deep King|z6|burbot|XL|5|8|22|tung|5|a
sill|Sill|Herring|z7|minnow|S|1|0.05|0.3|snabb|2|
skarpsill|Skarpsill|Sprat|z7|minnow|S|1|0.01|0.03|snabb|2|
lodda|Lodda|Capelin|z7|minnow|S|1|0.02|0.06|snabb|2|
vitling|Vitling|Whiting|z7|cod|M|1|0.2|1|ryck|2|
torsk|Torsk|Cod|z7|cod|L|2|1|10|tung|3|
skrubba|Skrubbskädda|Flounder|z7|flat|M|2|0.3|2|lugn|2|
tanglake|Tånglake|Eelpout|z7|eel|M|2|0.1|0.5|lugn|2|
stenbit|Stenbit|Lumpsucker|z7|lump|M|3|1|5|tung|4|
kolja|Kolja|Haddock|z8|cod|L|2|0.5|4|ryck|3|
sej|Sej|Saithe|z8|cod|L|2|1|8|snabb|3|
lyrtorsk|Lyrtorsk|Pollack|z8|cod|L|2|1|7|snabb|3|
polartorsk|Polartorsk|Polar Cod|z8|cod|S|2|0.05|0.3|snabb|3|n
rodspatta|Rödspätta|Plaice|z8|flat|M|2|0.3|3|lugn|3|
kungsfisk|Kungsfisk|Redfish|z8|perch|M|3|0.5|3|ryck|4|
havskatt|Havskatt|Wolffish|z8|wolf|L|3|2|12|vild|4|
piggvar|Piggvar|Turbot|z9|flat|L|3|2|12|tung|5|
frostsej|Frostsej|Frost Saithe|z9|cod|L|3|2|10|snabb|5|
halleflundra|Hälleflundra|Halibut|z9|flat|XL|4|10|40|tung|6|
norrskenstorsk|Norrskenstorsk|Aurora Cod|z9|cod|L|4|3|12|vild|6|a
ishavshajen|Ishavshajen|The Arctic Shark|z9|shark|XL|5|40|120|tung|6|a
julabborre|Julabborren|The Yule Perch|z1|perch|L|5|1.5|4|vild|2||12
midvinterlax|Midvinterlaxen|The Midwinter Salmon|z3|salmon|L|5|4|14|vild|3||1
rosenroding|Rosenrödingen|The Rose Char|z2|char|L|5|2|7|snabb|2||2
islossgadda|Islossningsgäddan|The Thaw Pike|z1|pike|XL|5|6|20|tung|3||3
varabborre|Vårabborre|Spring Perch|z1|perch|M|2|0.2|1.2|ryck|1|v
sippmort|Sippmört|Anemone Roach|z1|roach|S|3|0.1|0.5|snabb|2|v
varsik|Vårsik|Spring Whitefish|z2|whitefish|M|2|0.3|1.5|lugn|2|v
smaltoring|Smältvattenöring|Meltwater Trout|z3|trout|M|3|0.5|3|snabb|3|v
`;
export const FISKAR = RADER.trim().split('\n').map((r, i) => {
  const [id, sv, en, zon, form, stl, rar, kmin, kmax, typ, bete, natt, man] = r.split('|');
  return { i, id, sv, en, zon, form, stl, rar: +rar, kmin: +kmin, kmax: +kmax, typ, bete: +bete, natt: natt || '', man: +man || 0 };
});
export const FISK = Object.fromEntries(FISKAR.map((f) => [f.id, f]));
