"""Generates a 675-item (75 per category x 9 categories) fashion-accurate catalog into products.json."""
import json
import os

OUTPUT_PATH = os.path.join(os.path.dirname(__file__), "products.json")

COLOR_POOLS = {
    "Gowns": [
        {"name": "Bridal Ivory", "hex": "#F7F3EA", "image": "/collections/gowns-ivory.jpg"},
        {"name": "Champagne Pearl", "hex": "#E6D7C3", "image": "/collections/gowns-ivory.jpg"},
        {"name": "Midnight Sapphire", "hex": "#13223D", "image": "/collections/gowns-sapphire.jpg"},
        {"name": "Obsidian Velvet", "hex": "#141418", "image": "/collections/gowns.jpg"},
        {"name": "Cabernet", "hex": "#5C1B26", "image": "/collections/gowns.jpg"},
        {"name": "Dusty Rose", "hex": "#C99EA2", "image": "/collections/gowns-ivory.jpg"},
        {"name": "Emerald Silk", "hex": "#124E3F", "image": "/collections/gowns-emerald.jpg"},
        {"name": "Silver Mist", "hex": "#C8CCD4", "image": "/collections/gowns-sapphire.jpg"},
    ],
    "Sarees": [
        {"name": "Sindoor Crimson", "hex": "#9E1B24", "image": "/collections/sarees.jpg"},
        {"name": "Kanchipuram Gold", "hex": "#C89D46", "image": "/collections/sarees-ivory.jpg"},
        {"name": "Peacock Teal", "hex": "#115C63", "image": "/collections/sarees-teal.jpg"},
        {"name": "Rani Magenta", "hex": "#A8245B", "image": "/collections/sarees.jpg"},
        {"name": "Ivory & Zari", "hex": "#F3EDE0", "image": "/collections/sarees-ivory.jpg"},
        {"name": "Royal Purple", "hex": "#4A235A", "image": "/collections/sarees-teal.jpg"},
        {"name": "Forest Emerald", "hex": "#164A38", "image": "/collections/sarees-teal.jpg"},
        {"name": "Burnt Ochre", "hex": "#B56328", "image": "/collections/sarees-ivory.jpg"},
    ],
    "Suits - Men": [
        {"name": "Savile Charcoal", "hex": "#2E3138", "image": "/collections/suits-men.jpg"},
        {"name": "Midnight Navy", "hex": "#141E33", "image": "/collections/suits-men-navy.jpg"},
        {"name": "Obsidian Black", "hex": "#121316", "image": "/collections/suits-men.jpg"},
        {"name": "Warm Taupe", "hex": "#8B7D6B", "image": "/collections/suits-men.jpg"},
        {"name": "Heather Grey", "hex": "#7D828A", "image": "/collections/suits-men.jpg"},
        {"name": "Espresso Brown", "hex": "#3B2B23", "image": "/collections/suits-men-navy.jpg"},
        {"name": "Forest Moss", "hex": "#243B32", "image": "/collections/suits-men-navy.jpg"},
        {"name": "Ivory Dinner", "hex": "#EFECE4", "image": "/collections/suits-men.jpg"},
    ],
    "Suits - Women": [
        {"name": "Alabaster Ivory", "hex": "#F2EFE9", "image": "/collections/suits-women.jpg"},
        {"name": "Slate Charcoal", "hex": "#363A42", "image": "/collections/suits-women.jpg"},
        {"name": "Camel Oat", "hex": "#C5A888", "image": "/collections/suits-women.jpg"},
        {"name": "Blush Quartz", "hex": "#D8B6B4", "image": "/collections/suits-women-blush.jpg"},
        {"name": "Midnight Ink", "hex": "#161F33", "image": "/collections/suits-women-blush.jpg"},
        {"name": "Sage Mist", "hex": "#7E9A8B", "image": "/collections/suits-women.jpg"},
        {"name": "Burgundy", "hex": "#5E212B", "image": "/collections/suits-women-blush.jpg"},
        {"name": "Onyx", "hex": "#141416", "image": "/collections/suits-women.jpg"},
    ],
    "Coats - Men": [
        {"name": "Camel Hair", "hex": "#B68F66", "image": "/collections/coats-men.jpg"},
        {"name": "Charcoal Melton", "hex": "#2B2E35", "image": "/collections/coats-men-charcoal.jpg"},
        {"name": "Deep Navy", "hex": "#141D2E", "image": "/collections/coats-men-charcoal.jpg"},
        {"name": "Loden Olive", "hex": "#3E4A36", "image": "/collections/coats-men-charcoal.jpg"},
        {"name": "Espresso", "hex": "#382820", "image": "/collections/coats-men.jpg"},
        {"name": "Oatmeal Herringbone", "hex": "#C8BEB0", "image": "/collections/coats-men.jpg"},
        {"name": "Obsidian", "hex": "#131417", "image": "/collections/coats-men-charcoal.jpg"},
    ],
    "Coats - Women": [
        {"name": "Oatmeal Cashmere", "hex": "#DDD3C4", "image": "/collections/coats-women.jpg"},
        {"name": "Soft Camel", "hex": "#C19B72", "image": "/collections/coats-women.jpg"},
        {"name": "Sage Taupe", "hex": "#8D998C", "image": "/collections/coats-women-sage.jpg"},
        {"name": "Rosewood", "hex": "#9C6B6E", "image": "/collections/coats-women.jpg"},
        {"name": "Midnight Navy", "hex": "#192338", "image": "/collections/coats-women-sage.jpg"},
        {"name": "Chalk Ivory", "hex": "#F4F1EA", "image": "/collections/coats-women.jpg"},
        {"name": "Noir", "hex": "#151518", "image": "/collections/coats-women-sage.jpg"},
    ],
    "Scarfs - Men": [
        {"name": "Heather Grey", "hex": "#8B8F96", "image": "/collections/scarfs-men.jpg"},
        {"name": "Midnight Navy", "hex": "#1A253B", "image": "/collections/scarfs-men.jpg"},
        {"name": "Camel", "hex": "#B8936A", "image": "/collections/scarfs-men-bordeaux.jpg"},
        {"name": "Bordeaux", "hex": "#5B1E28", "image": "/collections/scarfs-men-bordeaux.jpg"},
        {"name": "Forest", "hex": "#1F3B30", "image": "/collections/scarfs-men-bordeaux.jpg"},
        {"name": "Oatmeal", "hex": "#D5CBB8", "image": "/collections/scarfs-men.jpg"},
        {"name": "Charcoal", "hex": "#2A2D34", "image": "/collections/scarfs-men.jpg"},
    ],
    "Scarfs - Women": [
        {"name": "Pastel Blush", "hex": "#E3C2C0", "image": "/collections/scarfs-women.jpg"},
        {"name": "Sage Pearl", "hex": "#B3C7BA", "image": "/collections/scarfs-women-sage.jpg"},
        {"name": "Champagne Silk", "hex": "#E8DCC8", "image": "/collections/scarfs-women.jpg"},
        {"name": "Dusty Lavender", "hex": "#C2B5CE", "image": "/collections/scarfs-women.jpg"},
        {"name": "Rosewood", "hex": "#A66E74", "image": "/collections/scarfs-women.jpg"},
        {"name": "Ivory", "hex": "#F5F2EB", "image": "/collections/scarfs-women-sage.jpg"},
        {"name": "Emerald", "hex": "#195244", "image": "/collections/scarfs-women-sage.jpg"},
    ],
    "Bespoke Fabrics": [
        {"name": "Natural Ecru", "hex": "#EAE4D7", "image": "/collections/fabrics.jpg"},
        {"name": "Charcoal", "hex": "#2C2F36", "image": "/collections/fabrics.jpg"},
        {"name": "Midnight", "hex": "#141E32", "image": "/collections/fabrics.jpg"},
        {"name": "Pastel Sage", "hex": "#A8C5B5", "image": "/collections/fabrics.jpg"},
        {"name": "Camel", "hex": "#BD9972", "image": "/collections/fabrics.jpg"},
        {"name": "Crimson", "hex": "#8E1D27", "image": "/collections/fabrics.jpg"},
    ],
}

FABRIC_POOLS = {
    "Gowns": [
        {"name": "Lyon Duchesse Silk Satin", "weight": "320g/m", "texture": "High-luster glossy face with structured architectural body"},
        {"name": "Parisian Silk Gazar", "weight": "165g/m", "texture": "Crisp, sculptural double-twist silk that holds voluminous tiers"},
        {"name": "French Chantilly Corded Lace", "weight": "110g/m", "texture": "Delicate sheer floral relief overlay with fine corded edges"},
        {"name": "Mulberry Silk Crepe Georgette", "weight": "135g/m", "texture": "Fluid matte drape with a soft, airy pebbled hand-feel"},
        {"name": "Como Iridescent Silk Taffeta", "weight": "195g/m", "texture": "Crisp plain-woven silk with luminous two-tone sheen"},
        {"name": "Crushed Couture Silk Velvet", "weight": "290g/m", "texture": "Plush, light-catching pile with rich evening movement"},
    ],
    "Sarees": [
        {"name": "Pure Kanchipuram Mulberry Silk", "weight": "440g/m", "texture": "Heavy korvai-interlocked silk with gold-dipped zari"},
        {"name": "Banarasi Katan Zari Brocade", "weight": "360g/m", "texture": "Tightly packed pure silk woven with intricate kadhua zari motifs"},
        {"name": "Chanderi Silk-Cotton Tissue", "weight": "120g/m", "texture": "Featherlight, sheer translucent weave with subtle metallic glow"},
        {"name": "Reversible Paithani Tapestry Silk", "weight": "390g/m", "texture": "Hand-interlocked tapestry weft with zero loose reverse floats"},
        {"name": "Bhagalpur Wild Tussar Silk", "weight": "210g/m", "texture": "Organic golden sheen with authentic hand-reeled slub texture"},
        {"name": "Kora Organza Handloom Silk", "weight": "105g/m", "texture": "Crisp, airy translucent drape accented with delicate zari borders"},
    ],
    "Suits - Men": [
        {"name": "Huddersfield Super 150s Worsted Wool", "weight": "270g/m", "texture": "Combed long-staple wool with sharp crease recovery"},
        {"name": "Dormeuil Wool-Mohair Barathea", "weight": "295g/m", "texture": "Crisp, breathable evening weave with subtle natural sheen"},
        {"name": "Scottish Harris Heritage Tweed", "weight": "420g/m", "texture": "Robust carded woolen yarn with rich multi-tone depth"},
        {"name": "Biella Flannel Chalkstripe Merino", "weight": "340g/m", "texture": "Brushed, supple winter wool with soft matte drape"},
        {"name": "Tropical High-Twist Fresco Wool", "weight": "240g/m", "texture": "Open-weave porous worsted engineered for warm-weather tailoring"},
        {"name": "Silk-Wool Midnight Jacquard", "weight": "300g/m", "texture": "Structured ceremonial weave with tonal jacquard luster"},
    ],
    "Suits - Women": [
        {"name": "Italian Double-Faced Crepe Wool", "weight": "285g/m", "texture": "Smooth, fluid drape that holds sharp lapel architecture"},
        {"name": "Silk-Wool Grain de Poudre", "weight": "265g/m", "texture": "Fine granular matte finish favored for Parisian power tailoring"},
        {"name": "Mongolian Cashmere-Merino Blend", "weight": "310g/m", "texture": "Velvety brushed hand-feel with effortless shoulder fall"},
        {"name": "Irish Linen-Mulberry Silk", "weight": "220g/m", "texture": "Crisp, breathable summer tailoring weave with subtle luster"},
        {"name": "Couture Silk-Velvet Jacquard", "weight": "330g/m", "texture": "Supple evening pile with clean sculpted waist definition"},
        {"name": "Virgin Tropical Gabardine", "weight": "235g/m", "texture": "Tightly woven diagonal twill with natural wrinkle resistance"},
    ],
    "Coats - Men": [
        {"name": "Heavyweight Melton Overcoat Wool", "weight": "620g/m", "texture": "Dense, wind-blocking felted wool with structured drape"},
        {"name": "Grade-A Mongolian Cashmere-Wool", "weight": "540g/m", "texture": "Lofty, insulating brushed pile with supple movement"},
        {"name": "British Cavalry Covert Twill", "weight": "510g/m", "texture": "Steep-angle durable twill built for longevity and rain resistance"},
        {"name": "Donegal Fleck Heritage Tweed", "weight": "560g/m", "texture": "Textured Irish woolen with signature colored neps"},
        {"name": "Double-Faced Pure Camel Hair", "weight": "520g/m", "texture": "Unusually warm, soft golden-taupe fleece with natural loft"},
    ],
    "Coats - Women": [
        {"name": "Double-Faced Virgin Cashmere", "weight": "480g/m", "texture": "Hand-split reversible layers with weightless cloud-like drape"},
        {"name": "Brushed Suri Alpaca-Wool", "weight": "510g/m", "texture": "Long-hair silky loft with rich winter warmth"},
        {"name": "Combed Cotton-Silk Gabardine", "weight": "310g/m", "texture": "Water-repellent storm-weave twill with crisp trench movement"},
        {"name": "Parisian Bouclé Couture Tweed", "weight": "430g/m", "texture": "Looped textured yarns with subtle tonal dimension"},
        {"name": "Virgin Merino Doeskin", "weight": "490g/m", "texture": "Closely sheared velvet-smooth wool with clean architectural lines"},
    ],
    "Scarfs - Men": [
        {"name": "2-Ply Scottish Brushed Cashmere", "weight": "190g/m", "texture": "Ultra-soft lofty warmth with zero itch against the collar"},
        {"name": "Como Printed Mulberry Twill Silk", "weight": "95g/m", "texture": "Smooth, cool diagonal silk weave with crisp drape"},
        {"name": "Baby Alpaca-Merino Herringbone", "weight": "210g/m", "texture": "Silky, durable chevron weave with subtle natural luster"},
        {"name": "Featherweight Cashmere-Modal Gauze", "weight": "125g/m", "texture": "Airy, trans-seasonal wrap with soft matte texture"},
    ],
    "Scarfs - Women": [
        {"name": "Hand-Rolled Como Twill Silk", "weight": "90g/m", "texture": "Luminous, supple silk that ties effortlessly without bulk"},
        {"name": "Grade-A Ladakhi Pashmina Cashmere", "weight": "160g/m", "texture": "Gossamer-fine hand-spun warmth with fluid shoulder drape"},
        {"name": "Whisper Silk Chiffon", "weight": "65g/m", "texture": "Translucent, floating weave ideal for evening layering"},
        {"name": "Silk-Velvet Burnout Devoré", "weight": "155g/m", "texture": "Raised velvet botanicals over sheer silk georgette"},
    ],
}

LINING_POOLS = {
    "Gowns": [
        "Pure Silk Habutai Lining",
        "Silk Organza Architectural Interlining",
        "Spiral-Steel Boned Silk Corsetry",
        "Horsehair Crinoline Hem Support",
        "Silk Crepe de Chine Breathable Slip",
    ],
    "Sarees": [
        "Pure Mulberry Unstitched Blouse Piece",
        "Hand-Stitched Zari Fall & Pico Finish",
        "Raw Tussar Contrast Blouse Cut",
        "Soft Silk-Cotton Breathable Fall Finish",
    ],
    "Suits - Men": [
        "Asahi Bemberg Cupro Full Lining",
        "Jacquard-Woven Silk Buggy Lining",
        "Paisley Bemberg Half-Lining",
        "Breathable Cotton-Cupro Sleeve Lining",
    ],
    "Suits - Women": [
        "Silk Charmeuse Full Lining",
        "Breathable Asahi Bemberg Cupro Lining",
        "Stretch Silk Crepe de Chine Lining",
        "Hand-Felled Unlined Double-Faced Seam",
    ],
    "Coats - Men": [
        "Quilted Bemberg Cupro Winter Lining",
        "Heavyweight Silk Twill Full Lining",
        "Tartan Wool-Back Buggy Lining",
        "Bemberg Cupro Half-Lined Back",
    ],
    "Coats - Women": [
        "Silk Charmeuse Full Lining",
        "Asahi Bemberg Cupro Lining",
        "Hand-Split Unlined Double-Faced Finish",
        "Lightweight Quilted Silk Interlining",
    ],
    "Scarfs - Men": [
        "Hand-Knotted Eyelash Fringe",
        "Hand-Rolled Couture Hem",
        "Self-Selvedge Mitered Edge",
    ],
    "Scarfs - Women": [
        "Hand-Rolled Como Couture Hem",
        "Hand-Knotted Silk Fringe",
        "Whipstitched Cashmere Border",
        "Delicate Picot Edge Finish",
    ],
}

CATEGORY_IMAGES = {
    "Gowns": "/collections/gowns.jpg",
    "Sarees": "/collections/sarees.jpg",
    "Suits - Men": "/collections/suits-men.jpg",
    "Suits - Women": "/collections/suits-women.jpg",
    "Coats - Men": "/collections/coats-men.jpg",
    "Coats - Women": "/collections/coats-women.jpg",
    "Scarfs - Men": "/collections/scarfs-men.jpg",
    "Scarfs - Women": "/collections/scarfs-women.jpg",
    "Bespoke Fabrics": "/collections/fabrics.jpg",
}

SILHOUETTES = {
    "Gowns": [
        ("Chantilly Bridal Corset", "sculpted strapless bodice with internal boning and a sweeping cathedral train", 2450),
        ("Duchess Satin Ballgown", "cinched waist and multi-layered crinoline skirt with dramatic volume", 2890),
        ("Mermaid Lace Silhouette", "contoured torso and hip line flaring below the knee into a scalloped hem", 2250),
        ("Balenciaga Gazar Column", "clean, architectural straight column cut from crisp double-twist silk gazar", 2600),
        ("Moulage Bias-Draped", "hand-draped on the atelier form for fluid, asymmetrical diagonal movement", 2380),
        ("Empire Velvet Pleated", "raised bustline waist releasing into an elongated, floor-skimming skirt", 1980),
        ("One-Shoulder Asymmetric", "sculptural single-strap neckline paired with a fluid side-slit drape", 1850),
        ("Halter Plisse Column", "sunburst-pleated bodice anchored by a clean halter collar", 1790),
        ("Drop-Waist Taffeta", "elongated torso meeting a crisp, rustling pleated taffeta skirt", 2150),
        ("Illusion Tulle Capelet", "sheer hand-appliquéd shoulder capelet over a sleek sheath base", 2540),
        ("Sweetheart Tiered", "cascading organza tiers balanced by a structured sweetheart bodice", 2420),
        ("Square-Neckline Sheath", "minimalist architectural neckline with clean princess-seam tailoring", 1680),
        ("Backless Cowl Slip", "bias-cut liquid satin with a low draped cowl back", 1720),
        ("Peplum Couture Peaked", "tailored waist peplum over a narrow floor-length column", 2090),
        ("off-Shoulder Draped", "softly folded portrait collar framing the collarbone", 2180),
    ],
    "Sarees": [
        ("Kanchipuram Korvai Temple", "interlocked contrast border and heavy gold-dipped zari temple motifs", 1450),
        ("Banarasi Kadhua Brocade", "dense handwoven floral jaal without loose reverse floats", 1380),
        ("Patan Double-Ikat Patola", "precision tie-dyed warp and weft geometric patterns identical on both sides", 2290),
        ("Paithani Bangdi Mor", "hand-interlocked tapestry pallu with peacock-in-bangle motifs", 1950),
        ("Chanderi Zari Butti", "featherlight translucent drape dotted with handwoven coin motifs", 680),
        ("Bhagalpur Wild Tussar", "rustic hand-reeled golden silk finished with minimalist zari edging", 740),
        ("Banarasi Shikargah", "narrative hunting-scene brocade woven in rich mulberry katan silk", 1620),
        ("Organza Kora Floral", "crisp sheer silk organza accented with delicate resham and zari vines", 820),
        ("Kanjivaram Vairaoosi", "fine needle-stripe body paired with a rich contrasting pethini pallu", 1320),
        ("Gadwal Kuttu Silk", "lightweight body interlocked to a crisp, ornate temple zari border", 980),
        ("Muga Assam Golden", "naturally golden wild silk prized for its enduring, luminous sheen", 1540),
        ("Jamdani Mulmul-Silk", "discontinuous weft floral motifs floating on an airy sheer ground", 890),
        ("Baluchari Mythological", "intricately woven narrative borders and pallu in lustrous mulberry silk", 1120),
        ("Maheshwari Narmada", "reversible wave-border drape combining silk warp with breathable cotton weft", 560),
        ("Tant-Silk Festive", "crisp, breathable Bengal weave elevated with metallic zari detailing", 520),
    ],
    "Suits - Men": [
        ("Savile Row Double-Breasted", "peak-lapel 6x2 button stance with hand-basted floating canvas", 1950),
        ("Mayfair Single-Breasted", "two-button notched lapel with structured roped shoulders", 1680),
        ("Belgravia Three-Piece", "tailored waistcoat and high-rise pleated trousers with crisp drape", 2150),
        ("Sartorial Neapolitan", "soft natural spalla camicia shoulder and sweeping 3-roll-2 lapel", 1820),
        ("Bespoke Royal Tuxedo", "silk-grosgrain shawl collar built for black-tie ceremonies", 2350),
        ("Hampton Slim Architectural", "clean dartless front with narrow trousers and sharp silhouette", 1590),
        ("Mayfair Chalkstripe", "classic wide-spaced chalkstripe cut with double-pleated trousers", 1890),
        ("Country Estate Norfolk", "belted tweed jacket with action-back pleats for outdoor ease", 1740),
        ("Milanese Barathea Dinner", "midnight peak-lapel dinner jacket with satin-covered buttons", 2280),
        ("Piccadilly Mandarin", "minimalist standing band collar with concealed placket tailoring", 1640),
        ("Windsor Windowpane", "bold tonal check aligned across every seam and pocket flap", 1790),
        ("Kensington Morning", "cutaway tailcoat silhouette paired with striped worsted trousers", 2490),
        ("Soho Unstructured Travel", "lightweight half-lined construction in high-twist crease-resistant wool", 1480),
        ("Burlington Glen Plaid", "heritage Prince of Wales check with ticket pocket and side adjusters", 1860),
        ("St. James Velvet Evening", "plush evening blazer paired with satin-striped wool trousers", 2190),
    ],
    "Suits - Women": [
        ("Parisian Le Smoking", "elongated satin-lapel tuxedo jacket with cigarette trousers", 1890),
        ("Ivory Architectural DB", "double-breasted peak-lapel blazer with fluid wide-leg trousers", 1760),
        ("Atelier Belted Hourglass", "cinched waist silhouette with sculpted hip flare and straight pants", 1690),
        ("Monaco Cropped Blazer", "sharp cropped proportions paired with high-waisted palazzo trousers", 1580),
        ("Milanese Soft-Shoulder", "relaxed, unpadded shoulder line in double-faced crepe wool", 1720),
        ("Savile Collarless", "clean jewel-neck tailoring with concealed hook-and-bar closure", 1620),
        ("Riviera Linen-Silk", "breathable warm-weather two-piece with relaxed resort drape", 1390),
        ("Capri Shawl-Lapel", "sweeping curved collar in luminous grain de poudre", 1840),
        ("Mayfair Pinstripe", "elongating vertical pinstripe with sharp tailored cuffs", 1650),
        ("Geneva Three-Piece", "fitted vest, single-breasted jacket, and tailored flared trousers", 1960),
        ("Kyoto Wrap-Front", "asymmetrical tie-waist blazer with fluid pleated trousers", 1740),
        ("Chelsea Cape-Sleeve", "split-sleeve couture jacket offering dramatic arm movement", 1920),
        ("Oslo Minimalist", "single-button architectural cut with clean welt pockets", 1540),
        ("Vienna Velvet Evening", "rich evening pile cut with sharp satin-trimmed lapels", 2050),
        ("Zurich Pleated-Back", "knife-pleated back vent detail for effortless stride", 1680),
    ],
    "Coats - Men": [
        ("Chesterfield Velvet-Collar", "knee-length fly-front overcoat with classic contrast velvet collar", 1980),
        ("Polo Double-Breasted", "wide ulster lapels, turnback cuffs, and half-belted back", 2150),
        ("Raglan Balmacaan", "single-piece raglan sleeves allowing effortless layering over suits", 1840),
        ("British Covert Coat", "short tailored riding coat with signature four-row stitched cuffs", 1790),
        ("Guard's Greatcoat", "full-length formal double-breasted winter coat with inverted back pleat", 2380),
        ("Belted Trench Overcoat", "storm-flap silhouette with D-ring waist belt and horn buttons", 1690),
        ("Crombie Town Coat", "clean three-button city overcoat with ticket pocket and crisp drape", 1890),
        ("Loden Alpine Cape-Back", "weather-shedding wool cut with deep underarm gussets", 1750),
        ("Car Coat Minimalist", "mid-thigh straight cut built for daily transit and travel", 1540),
        ("Ulster Storm-Collar", "deep buttoned storm tab at the throat for harsh winter winds", 2080),
        ("Pea Coat Naval", "heavyweight double-breasted short coat with anchor-inspired horn buttons", 1490),
        ("Opera Cape Overcoat", "dramatic sweeping silhouette lined in luminous silk twill", 2450),
        ("Duffle Heritage", "toggle-fastened hooded winter coat in dense felted wool", 1580),
        ("Macaroni Slim Chesterfield", "high-armhole tailored city coat in smooth doeskin wool", 1920),
        ("Shearling-Collar Aviator", "long tailored wool body topped with a detachable plush collar", 2290),
    ],
    "Coats - Women": [
        ("Double-Faced Wrap Robe", "unlined hand-split cashmere coat tied with a wide self-fabric belt", 2180),
        ("Tailored Camel Trench", "epaulettes, storm shield, and fluid below-the-knee drape", 1790),
        ("Cocoon Egg-Silhouette", "dropped shoulders and curved architectural volume in brushed alpaca", 1950),
        ("Princess-Line Fit & Flare", "cinched bodice releasing into a pleated, feminine skirted hem", 1880),
        ("Double-Breasted Reefer", "crisp military-inspired lapels with horn buttons and welt pockets", 1740),
        ("Bouclé Chanel-Cut", "collarless braided-trim coat in multi-tonal textured tweed", 2050),
        ("Maxi Duster Overcoat", "ankle-skimming minimalist column with deep side walking vents", 2120),
        ("Funnel-Neck Cashmere", "sculpted high standing collar that shields against winter drafts", 1990),
        ("Capelet Sleeve Coat", "split kimono-style sleeves ideal for layering over evening gowns", 2240),
        ("Raglan Oversized Boyfriend", "relaxed, slouchy proportions balanced by crisp notched lapels", 1690),
        ("Swing A-Line", "flared silhouette from shoulder to hem in smooth virgin doeskin", 1820),
        ("Shawl-Collar Teddy", "plush brushed suri alpaca with deep patch pockets", 1940),
        ("Peplum Tailored Coat", "flared waist seam accentuating the silhouette over slim trousers", 1860),
        ("Asymmetric Zip Coat", "modern diagonal closure with clean collarless neckline", 1640),
        ("Opera Velvet Coat", "floor-length evening coat crafted in rich, light-catching pile", 2490),
    ],
    "Scarfs - Men": [
        ("Savile Fringed Cashmere", "classic rectangular winter wrap finished with hand-twisted fringe", 340),
        ("Como Geometric Silk Ascot", "diagonal twill silk printed in subtle architectural medallions", 290),
        ("Herringbone Lambswool", "traditional chevron weave offering crisp warmth over overcoats", 260),
        ("Reversible Double-Face", "two tonal shades woven into a single seamless cashmere layer", 420),
        ("Opera Silk Tassel", "long evening dress scarf crafted in lustrous ivory silk", 360),
        ("Donegal Fleck Knit", "textured Irish wool scarf with subtle multi-color flecks", 250),
        ("Paisley Jacquard Modal", "lightweight trans-seasonal drape with fine fringed ends", 280),
        ("Ribbed Fisherman Cashmere", "chunky tactile rib knit built for bitter cold", 390),
        ("Tartan Heritage Clan", "brushed wool check woven on traditional Scottish looms", 270),
        ("Micro-Houndstooth", "sharp black-and-oatmeal tailoring pattern in fine merino", 310),
        ("Tubular Silk-Backed", "printed Como silk front backed with warm brushed cashmere", 460),
        ("Minimalist Gauze Wrap", "airy featherweight weave for spring evenings and travel", 320),
        ("Cable-Knit Alpaca", "soft sculpted cable pattern with natural thermal loft", 330),
        ("Pin-Dot Evening Silk", "understated tonal dot motif for tuxedo and dinner-suit wear", 340),
        ("Windowpane Cashmere", "clean grid check in muted neutral tones", 380),
    ],
    "Scarfs - Women": [
        ("Como Hand-Rolled Carré", "classic 90cm square twill silk with hand-rolled couture edges", 380),
        ("Ladakhi Pashmina Stole", "gossamer-light hand-spun cashmere wrap for shoulder draping", 520),
        ("Chiffon Infinity Loop", "effortless continuous loop in floating, translucent silk chiffon", 270),
        ("Devoré Velvet Evening", "sheer silk georgette etched with plush botanical velvet motifs", 440),
        ("Jamawar Woven Shawl", "intricate all-over paisley tapestry weave in fine wool-silk", 640),
        ("Metallic Lurex Wrap", "shimmering evening stole woven with fine champagne threads", 360),
        ("Ombre Cashmere Gauze", "graduated pastel dye transition on featherlight cashmere", 410),
        ("Long Skinny Neck Ribbon", "slender silk twill tie designed for blouses and tailored collars", 210),
        ("Botanical Silk Oblong", "generous rectangular silk wrap featuring hand-illustrated florals", 350),
        ("Picot-Edge Merino", "delicate scalloped wool border with airy daytime warmth", 290),
        ("Plisse Pleated Silk", "micro-pleated silk rectangle that holds sculptural texture", 390),
        ("Eyelash-Fringe Modal", "soft, fluid modal-cashmere blend for effortless everyday layering", 260),
        ("Bridal Organza Cape-Wrap", "crisp sheer silk wrap structured to frame evening gowns", 450),
        ("Double-Sided Jacquard", "reversible tonal floral motif in lustrous mulberry silk", 480),
        ("Oversized Blanket Wrap", "generous travel-ready cashmere throw with whipstitched edges", 590),
    ],
}

FABRIC_EDITION_PREFIXES = [
    ("Atelier", 1.0),
    ("Heritage", 1.08),
    ("Couture", 1.18),
    ("Edition", 0.94),
    ("Grand", 1.24),
]

FABRIC_VAULT_NAMES = [
    ("Mongolian Brushed Cashmere", "280g/m", "Velvety, lofty two-ply twill", "Bespoke Overcoats & Winter Suits", 185),
    ("Como Mulberry Twill Silk", "110g/m", "Diagonal fine-rib luminous drape", "Couture Scarves & Gown Linings", 115),
    ("Huddersfield Super 160s Wool", "260g/m", "Ultra-fine combed worsted", "Savile Row Business & Wedding Suits", 165),
    ("Kanchipuram Pure Zari Silk", "420g/m", "Dense korvai-interlocked silk", "Bridal Sarees & Ceremonial Blouses", 195),
    ("Lyon Heavy Duchesse Satin", "320g/m", "High-luster sculpted silk face", "Bridal Ballgowns & Evening Bodices", 175),
    ("French Chantilly Corded Lace", "110g/m", "Sheer floral corded relief", "Bridal Overlays & Couture Sleeves", 210),
    ("Harris Heritage Carded Tweed", "440g/m", "Robust multi-tone Scottish wool", "Country Jackets & Winter Coats", 130),
    ("Parisian Silk Gazar", "165g/m", "Crisp double-twist architectural silk", "Sculptural Gowns & Voluminous Tiers", 155),
    ("Bhagalpur Wild Tussar Silk", "205g/m", "Organic golden slubbed weave", "Artisanal Sarees & Resort Tailoring", 95),
    ("Biella Flannel Chalkstripe", "340g/m", "Brushed soft-finish merino", "Double-Breasted Winter Suits", 145),
    ("Chanderi Silk-Cotton Tissue", "115g/m", "Translucent airy metallic sheen", "Summer Sarees & Festive Dupattas", 88),
    ("Double-Faced Virgin Cashmere", "490g/m", "Hand-splittable reversible layers", "Unlined Luxury Wrap Coats", 260),
    ("Dormeuil Wool-Mohair Barathea", "290g/m", "Crisp, breathable evening weave", "Tuxedos & Formal Evening Tailoring", 170),
    ("Italian Double-Faced Crepe", "285g/m", "Smooth, fluid matte drape", "Women's Power Suits & Dresses", 140),
    ("Irish Linen-Mulberry Silk", "220g/m", "Crisp, cool summer blend", "Warm-Weather Suits & Blazers", 110),
]

FABRIC_FINISHES = ["Raw Mill Cut", "Pre-Steamed & Shrunk", "Sanforized Tailor Prep", "Hand-Edged Swatch Cut", "Selvedge-Stamped Bolt"]


def build_catalog():
    orig_path = os.path.join(os.path.dirname(__file__), "original_products.json")
    originals = []
    if os.path.exists(orig_path):
        with open(orig_path, "r", encoding="utf-8-sig") as f:
            originals = json.load(f)

    products = []
    seen_names_by_cat = {}

    # 1. Preserve & enrich ALL original items from original_products.json
    for idx, orig in enumerate(originals):
        cat = orig["category"]
        seen_names_by_cat.setdefault(cat, set()).add(orig["name"].lower())
        orig_matrix = orig.get("customization_matrix") or {}
        if isinstance(orig_matrix, str):
            try:
                orig_matrix = json.loads(orig_matrix)
            except Exception:
                orig_matrix = {}

        colors = COLOR_POOLS.get(cat, COLOR_POOLS["Gowns"])
        rot_colors = [colors[(idx + j) % len(colors)] for j in range(min(6, len(colors)))]
        card_img = orig.get("image_url") or rot_colors[0].get("image", CATEGORY_IMAGES.get(cat, "/collections/gowns.jpg"))

        if cat == "Bespoke Fabrics":
            ppm = orig_matrix.get("price_per_meter") or (95 + (idx % 7) * 20)
            enriched_matrix = {
                "base_price": ppm,
                "price_per_meter": ppm,
                "weight_gsm": orig_matrix.get("weight_gsm", "240g/m"),
                "weave_texture": orig_matrix.get("weave_texture", "Fine mill-woven bespoke textile"),
                "use_case": orig_matrix.get("use_case", "Bespoke Tailoring & Couture"),
                "min_cut_length_meters": orig_matrix.get("min_cut_length_meters", 2),
                "colors": rot_colors,
            }
        else:
            cat_fabrics = FABRIC_POOLS.get(cat, FABRIC_POOLS["Gowns"])
            orig_fabrics = orig_matrix.get("fabrics") if isinstance(orig_matrix.get("fabrics"), list) else []
            merged_fabrics = list(orig_fabrics)
            existing_fab_names = {f.get("name", "").lower() for f in merged_fabrics if isinstance(f, dict)}
            for j in range(len(cat_fabrics)):
                cand = cat_fabrics[(idx + j) % len(cat_fabrics)]
                if cand["name"].lower() not in existing_fab_names:
                    merged_fabrics.append(cand)
                    existing_fab_names.add(cand["name"].lower())
                if len(merged_fabrics) >= 5:
                    break

            cat_linings = LINING_POOLS.get(cat, LINING_POOLS["Gowns"])
            orig_linings = orig_matrix.get("lining_options") if isinstance(orig_matrix.get("lining_options"), list) else []
            merged_linings = list(orig_linings)
            existing_lin = {l.lower() for l in merged_linings}
            for j in range(len(cat_linings)):
                cand_l = cat_linings[(idx + j) % len(cat_linings)]
                if cand_l.lower() not in existing_lin:
                    merged_linings.append(cand_l)
                    existing_lin.add(cand_l.lower())

            base_sil_price = SILHOUETTES.get(cat, [("Base", "", 1500)])[idx % len(SILHOUETTES.get(cat, [("Base", "", 1500)]))][2]
            enriched_matrix = {
                "base_price": orig_matrix.get("base_price") or base_sil_price,
                "colors": rot_colors,
                "fabrics": merged_fabrics,
                "lining_options": merged_linings,
            }

        products.append({
            "base_product_id": orig["base_product_id"],
            "name": orig["name"],
            "category": cat,
            "description": orig.get("description", ""),
            "image_url": card_img,
            "customization_matrix": enriched_matrix,
        })

    # 2. Top up each of the 8 apparel categories to 75 items
    for category, base_silhouettes in SILHOUETTES.items():
        colors = COLOR_POOLS[category]
        fabrics = FABRIC_POOLS[category]
        linings = LINING_POOLS[category]
        img = CATEGORY_IMAGES[category]
        cat_slug = category.lower().replace(" - ", "_").replace(" ", "_")
        existing_count = sum(1 for p in products if p["category"] == category)
        cat_seen = seen_names_by_cat.setdefault(category, set())

        idx_counter = 1
        for ed_name, price_mult in FABRIC_EDITION_PREFIXES:
            for sil_idx, (sil_name, sil_desc, base_price) in enumerate(base_silhouettes):
                if existing_count >= 75:
                    break
                full_name = f"{ed_name} {sil_name}"
                if full_name.lower() in cat_seen:
                    continue
                cat_seen.add(full_name.lower())
                pid = f"prod_{cat_slug}_gen_{idx_counter:03d}"
                rot_fabrics = [fabrics[(sil_idx + j) % len(fabrics)] for j in range(min(5, len(fabrics)))]
                rot_linings = [linings[(sil_idx + j) % len(linings)] for j in range(len(linings))]
                rot_colors = [colors[(sil_idx + idx_counter + j) % len(colors)] for j in range(min(6, len(colors)))]
                price = int(round((base_price * price_mult) / 10.0) * 10)

                lead_fabric = rot_fabrics[0]["name"]
                lead_color = rot_colors[0]["name"]
                card_img = rot_colors[0].get("image", img)
                description = (
                    f"{full_name} crafted with a {sil_desc}. "
                    f"Tailored in {lead_fabric} and finished in {lead_color}, "
                    f"offering {rot_fabrics[0]['texture'].lower()}."
                )

                products.append({
                    "base_product_id": pid,
                    "name": full_name,
                    "category": category,
                    "description": description,
                    "image_url": card_img,
                    "customization_matrix": {
                        "base_price": price,
                        "colors": rot_colors,
                        "fabrics": rot_fabrics,
                        "lining_options": rot_linings,
                    },
                })
                idx_counter += 1
                existing_count += 1
            if existing_count >= 75:
                break

    # 3. Top up Bespoke Fabrics to 75 items
    fab_colors = COLOR_POOLS["Bespoke Fabrics"]
    fab_existing = sum(1 for p in products if p["category"] == "Bespoke Fabrics")
    fab_seen = seen_names_by_cat.setdefault("Bespoke Fabrics", set())
    fab_idx = 1
    for fin_idx, finish in enumerate(FABRIC_FINISHES):
        for m_idx, (f_name, gsm, texture, use_case, ppm) in enumerate(FABRIC_VAULT_NAMES):
            if fab_existing >= 75:
                break
            full_name = f"{f_name} ({finish})"
            if full_name.lower() in fab_seen:
                continue
            fab_seen.add(full_name.lower())
            pid = f"fabric_gen_{fab_idx:03d}"
            price_m = int(round(ppm * (1.0 + 0.06 * fin_idx)))
            rot_colors = [fab_colors[(m_idx + j) % len(fab_colors)] for j in range(5)]
            products.append({
                "base_product_id": pid,
                "name": full_name,
                "category": "Bespoke Fabrics",
                "description": (
                    f"Mill-direct {f_name} prepared as a {finish.lower()}. "
                    f"Features {texture.lower()} at {gsm}, ideal for {use_case.lower()}."
                ),
                "image_url": CATEGORY_IMAGES["Bespoke Fabrics"],
                "customization_matrix": {
                    "base_price": price_m,
                    "price_per_meter": price_m,
                    "weight_gsm": gsm,
                    "weave_texture": texture,
                    "use_case": use_case,
                    "min_cut_length_meters": 2 if "Suit" in use_case or "Coat" in use_case else 1,
                    "colors": rot_colors,
                },
            })
            fab_idx += 1
            fab_existing += 1
        if fab_existing >= 75:
            break

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(products, f, indent=2, ensure_ascii=False)

    print(f"Generated {len(products)} products across {len(set(p['category'] for p in products))} categories.")


if __name__ == "__main__":
    build_catalog()
