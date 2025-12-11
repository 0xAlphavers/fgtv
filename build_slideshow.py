
import re
import os

HOST_DIR = os.path.dirname(os.path.abspath(__file__))
SOURCE_FILE = os.path.join(HOST_DIR, 'slide html.txt')
OUTPUT_FILE = os.path.join(HOST_DIR, 'webapp/index.html')

# Template for Single Page Slideshow
HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8"/>
    <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
    <title>edQorta Presentation</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet"/>
    <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&family=Inter:wght@300;400;500;600&family=Space+Grotesk:wght@500;700&display=swap" rel="stylesheet"/>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body { background-color: #0f172a; margin: 0; overflow: hidden; height: 100vh; display: flex; align-items: center; justify-content: center; font-family: 'Inter', sans-serif; }
        .heading-font { font-family: 'Poppins', sans-serif; }
        .accent-font { font-family: 'Space Grotesk', sans-serif; }
        
        /* Slide Container */
        #viewport {
            width: 100vw;
            height: 100vh;
            position: relative;
            background: #0f172a;
        }
        
        /* The Slides */
        .slide {
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            opacity: 0;
            pointer-events: none;
            transition: opacity 0.5s ease-in-out, transform 0.5s ease;
            transform: scale(0.98);
            display: flex; /* Centering content */
            align-items: center;
            justify-content: center;
        }
        
        .slide.active {
            opacity: 1;
            pointer-events: auto;
            transform: scale(1);
            z-index: 10;
        }
        
        /* Inner Content Wrapper (The 1280x720 logic) */
        .slide-content {
            width: 1280px;
            height: 720px;
            background: white;
            position: relative;
            box-shadow: 0 0 50px rgba(0,0,0,0.5);
            /* We will scale this via JS to fit screen */
            transform-origin: center center;
        }
        
        /* Navigation Overlay */
        .nav-controls {
            position: fixed;
            bottom: 30px;
            left: 50%;
            transform: translateX(-50%);
            z-index: 50;
            display: flex;
            gap: 20px;
            background: rgba(15, 23, 42, 0.8);
            padding: 12px 24px;
            border-radius: 99px;
            backdrop-filter: blur(8px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            align-items: center;
        }
        
        .nav-btn {
            background: transparent;
            border: none;
            color: white;
            cursor: pointer;
            width: 40px;
            height: 40px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            transition: all 0.2s;
            font-size: 1.2rem;
        }
        .nav-btn:hover { background: rgba(255,255,255,0.2); transform: scale(1.1); }
        
        .counter { color: #94a3b8; font-family: 'Space Grotesk', monospace; font-weight: bold; min-width: 60px; text-align: center; }
        
        /* Custom Overrides */
        %CUSTOM_CSS%
    </style>
</head>
<body>

<div id="viewport">
    %SLIDES%
</div>

<div class="nav-controls">
    <button class="nav-btn" onclick="goToSlide(current - 1)"><i class="fas fa-arrow-left"></i></button>
    <div class="counter"><span id="curr">1</span> / <span id="total">20</span></div>
    <button class="nav-btn" onclick="goToSlide(current + 1)"><i class="fas fa-arrow-right"></i></button>
    <button class="nav-btn" onclick="toggleFS()" title="Fullscreen"><i class="fas fa-expand"></i></button>
</div>

<script>
    let current = 1;
    const total = %TOTAL_SLIDES%;
    
    function goToSlide(n) {
        if (n < 1) n = 1;
        if (n > total) n = total;
        current = n;
        
        // Update DOM
        document.querySelectorAll('.slide').forEach(s => s.classList.remove('active'));
        document.getElementById('slide-' + n).classList.add('active');
        document.getElementById('curr').innerText = n;
    }
    
    function toggleFS() {
        if (!document.fullscreenElement) {
            document.documentElement.requestFullscreen();
        } else {
            if (document.exitFullscreen) document.exitFullscreen();
        }
    }
    
    // Keyboard
    document.addEventListener('keydown', (e) => {
        if (e.key === 'ArrowRight' || e.key === ' ') goToSlide(current + 1);
        if (e.key === 'ArrowLeft') goToSlide(current - 1);
    });
    
    // Smart Scaling
    function resize() {
        const slides = document.querySelectorAll('.slide-content');
        const ww = window.innerWidth;
        const wh = window.innerHeight;
        const sw = 1280;
        const sh = 720;
        
        // Reserve 100px at bottom for controls so they don't overlap slide content
        const availableHeight = wh - 100;
        
        const scale = Math.min(ww / sw, availableHeight / sh) * 0.95; 
        
        slides.forEach(el => {
            el.style.transform = `scale(${scale})`;
        });
    }
    
    window.addEventListener('resize', resize);
    setInterval(resize, 500); // Polling for safety
    resize();

</script>
</body>
</html>
"""

def main():
    with open(SOURCE_FILE, 'r', encoding='utf-8') as f:
        data = f.read()

    parts = re.split(r'(Slide \d+)', data)
    
    slides = []
    collected_css = set()
    current_num = 0
    
    for part in parts:
        if part.strip().startswith("Slide "):
            try:
                current_num = int(part.replace("Slide ", ""))
            except: pass
        elif "<!DOCTYPE" in part:
            # Process content
            css_matches = re.findall(r'<style>(.*?)</style>', part, re.DOTALL)
            for c in css_matches: collected_css.add(c)
            
            body_match = re.search(r'<body[^>]*>(.*?)</body>', part, re.DOTALL)
            if body_match:
                inner = body_match.group(1).strip()
                
                # --- MODIFICATIONS ---
                # Slide 2: Amaka
                if current_num == 2:
                    inner = inner.replace('https://page.gensparksite.com/slides_images/50533739605ac0bd6f9d8a668c1bc427.webp', 'images/amaka.png')
                
                # Slide 3: EFCC Letter (CRITICAL FIX)
                if current_num == 3:
                     # 1. Clean wrappers
                     inner = inner.replace('class="w-[35%] h-full p-12', 'class="w-[35%] h-full p-8"')
                     inner = inner.replace('class="w-[65%] h-full bg-black/20 relative flex items-center justify-center p-12"', 
                                           'class="w-[65%] h-full bg-black/20 relative flex items-center justify-center p-0 overflow-hidden"')

                     # 2. Inject Image - Massive and Clear
                     # We replace the text placeholder block completely
                     if 'Insert EFCC Letter Photo Here' in inner:
                         # We replace the container that holds the placeholder text
                         inner = re.sub(
                             r'<div class="relative w-full h-full max-w-2xl.*?</div>\s*<!-- Caption',
                             '''
                             <div class="w-full h-full relative group">
                                <img src="images/efcc.jpg" class="w-full h-full object-contain bg-gray-900" alt="EFCC Letter">
                             </div>
                             <!-- Caption
                             ''',
                             inner, flags=re.DOTALL
                         )
                         # Note: The regex cut off the closing div of the placeholder, we replaced with our div.
                         # And we kept <!-- Caption to continue the rest.
                         # Cleaner approach: Just replace the inner text block.
                         # But let's try the simpler "inner text" replace again if regex is fragile.
                         
                         placeholder_inner = re.search(r'<div class="text-center p-8">.*?</div>', inner, re.DOTALL)
                         if placeholder_inner:
                             inner = inner.replace(
                                 'max-w-2xl bg-gray-800 rounded-xl border-2 border-dashed border-gray-600',
                                 'w-full h-full bg-gray-900 border-none'
                             )
                             # Inject Img
                             inner = inner.replace(placeholder_inner.group(0), 
                                '<div class="absolute inset-0 z-20"><img src="images/efcc.jpg" class="w-full h-full object-contain" alt="EFCC"></div>')
                
                # Slide 20: Images
                if current_num == 20:
                     inner = inner.replace('https://www.genspark.ai/image_placeholder.png', 'images/past.png')
                     inner = inner.replace('https://page.gensparksite.com/slides_images/38e7551ebf5d47bc44e7757b3e1f26be.webp', 'images/future.png')

                # --- CONTENT REFINEMENTS (User Request) ---
                
                # Slide 1: Magnetic Intro (User Request)
                if current_num == 1:
                    # Replace the main H1 and subtext
                    # Target: "The Trust Layer for <br/> <span... African Real Estate</span>"
                    # We will replace the whole hero text block if possible or just inner text.
                    # Text: "Building the "Uber of Real Estate"—a social marketplace..."
                    
                    old_h1_chunk = 'The Trust Layer for <br/>\n<span class="text-transparent bg-clip-text" style="background-image: linear-gradient(to right, #38BDF8, #2DD4BF); -webkit-background-clip: text; color: #38BDF8;">African Real Estate</span>'
                    new_h1_chunk = 'Open-Sourcing the <br/>\n<span class="text-transparent bg-clip-text" style="background-image: linear-gradient(to right, #38BDF8, #2DD4BF); -webkit-background-clip: text; color: #38BDF8;">Trust Economy</span>'
                    
                    # Try to replace H1 if strict match, otherwise fallback to replacing the paragraph which is more unique
                    # Actually, the user wants "edqorta is building..." concept.
                    # Let's rewrite the H1 to be punchy and the p to be the explanation.
                    
                    # Pattern matching the H1
                    inner = re.sub(r'<h1 class="text-6xl.*?</h1>', 
                                   """<h1 class="text-5xl font-extrabold leading-[1.1] mb-6 tracking-tight">
                                   The Foundational <span class="text-transparent bg-clip-text" style="background-image: linear-gradient(to right, #38BDF8, #2DD4BF); -webkit-background-clip: text; color: #38BDF8;">Social Trust Layer</span>
                                   </h1>""", inner, flags=re.DOTALL)
                                   
                    # Pattern matching the p (Subtext)
                    # "Building the "Uber of Real Estate"—a social marketplace..."
                    new_p = """
                    We are <strong>open-sourcing agentic work</strong>. Just as Uber democratized transport, edQorta empowers <em>anyone</em> to become a verified agent—driving a new gig economy of trust and financial empowerment.
                    """
                    inner = re.sub(r'<p class="text-xl text-gray-300 mb-8 max-w-xl leading-relaxed font-light">.*?</p>', 
                                   f'<p class="text-xl text-gray-300 mb-8 max-w-xl leading-relaxed font-light">{new_p}</p>', 
                                   inner, flags=re.DOTALL)

                # Slide 8: Nov 2025 refinement + Next Milestone + LAYOUT FIX
                if current_num == 8:
                    old_text = 'Onboarded first cohort of Community Agents. Validated gig-economy incentive model.'
                    new_text = 'Built the gig-economy incentive model and partner with CGRF & Gadaff foundation for empowernment out-reach using the gig econonmy model for validation.'
                    inner = inner.replace(old_text, new_text)
                    
                    # FIX: Switch to 2 rows grid (grid-cols-3) instead of 6 cols
                    # The original had grid-cols-5. We want to fit 6 items.
                    # 6 cols in 1280px is ~200px per card. Tight but possible? 
                    # The user said "out of alignment".
                    # Let's change `grid-cols-5` to `grid-cols-3` and manage the row wrapping or `grid-cols-3 gap-y-12`.
                    inner = inner.replace('grid-cols-5', 'grid-cols-3 gap-y-12')
                    
                    # We also need to fix the "timeline line" (the horizontal bars).
                    # The original CSS has absolute bars. Breaking into 2 rows might look weird with a single line.
                    # For a quick fix that looks "balanced":
                    # We will Hide the absolute connector lines (`timeline-line` etc) because re-calculating them for 2 rows is hard via regex.
                    # We'll rely on the cards themselves.
                    inner = re.sub(r'<div class="absolute top-1/2 left-0 w-full h-1 bg-slate-100.*?</div>', '', inner)
                    inner = re.sub(r'<div class="absolute top-1/2 left-0 w-3/4 h-1 bg-gradient.*?</div>', '', inner)
                    
                    # Remove the "mt-32" offsets which created the zig-zag, to make it a clean grid.
                    inner = inner.replace('mt-32', '') 
                    
                    # Inject NEXT Milestone (Card 6)
                    # We inject it at the end of the grid.
                    # Unique closer: `Validating pilot expansion strategy.\n</p>\n</div>\n</div>\n</div>`
                    if 'Validating pilot expansion strategy.' in inner:
                        new_card = """
                        <!-- Milestone 6: NEXT -->
                        <div class="timeline-card relative group">
                            <div class="absolute top-0 right-0 p-2"><span class="inline-block px-2 py-1 bg-teal-100 text-teal-700 text-[10px] font-bold rounded">NEXT</span></div>
                            <div class="bg-white p-5 rounded-xl border border-teal-200 shadow-sm group-hover:shadow-md transition-all h-full">
                                <h3 class="text-sm font-bold text-slate-800 mb-1">Payments & Scale</h3>
                                <p class="text-xs text-slate-500 leading-relaxed">
                                Integrate Monify by Moniepoint for secure in-app payment, settlement and transaction system.
                                </p>
                            </div>
                        </div>
                        """
                        # We use the regex to append inside the grid
                        inner = re.sub(r'(</div>\s*</div>\s*<!-- Metrics Footer -->)', new_card + r'\1', inner)

                # Slide 10: Remove investor block, change Hub text
                if current_num == 10:
                    # Remove Investor Interest Block (Lines 1492-1512 approx)
                    # It starts with "Investor Interest" in h4
                    # Pattern: <div class="validation-card ..."> ... Investor Interest ... </div> ... </div>
                    # We'll use a regex that matches the card containing "Investor Interest".
                    # We match `<div class="validation-card` ... `Investor Interest` ... `</div>`
                    # Since nested divs are tricky, we'll strip by specific text content range if regex fails,
                    # but here "Investor Interest" block is at the end of the column.
                    # It's inside `col-span-5`.
                    # We can try to replace the known unique header line + content.
                    # Header: `<div class="validation-card bg-slate-900 text-white p-6 rounded-2xl mt-auto">`
                    # This class string is unique enough combined with `mt-auto`.
                    
                    block_start = '<div class="validation-card bg-slate-900 text-white p-6 rounded-2xl mt-auto">'
                    if block_start in inner:
                        # Find start index
                        start_idx = inner.find(block_start)
                        # This block ends with `</div>` then `</div>` (closing col-span-5).
                        # Let's just find the `</div>` that corresponds. 
                        # It is risky to guess closing div. 
                        # However, looking at the file, it's the LAST element in `col-span-5`.
                        # It is followed by `</div>` (closing col-span-5) and then `<!-- Footer Validation Strip -->`.
                        # So we can remove everything from `block_start` up to `</div>` (containing "Investor Interest") before `<!-- Footer`.
                        # Regex: `block_start.*?</div>\s*</div>\s*<!-- Footer`? No.
                        # Let's Regex replace: `<div class="validation-card bg-slate-900[^>]*>.*?Investor Interest.*?</div>\s*(?=</div>\s*<!-- Footer)`
                        inner = re.sub(r'<div class="validation-card bg-slate-900 text-white p-6 rounded-2xl mt-auto">.*?Investor Interest.*?</div>', '', inner, flags=re.DOTALL)
                    
                    # Text Update: Hub
                    # "edQorta represents exactly the kind of locally-relevant..."
                    curr_hub_text = '"edQorta represents exactly the kind of locally-relevant, scalable solution we want to champion. It\'s the first IIH incubated project solving real housing problems for Africa."'
                    new_hub_text = '"edQorta got selected into the accelerator program."'
                    inner = inner.replace(curr_hub_text, new_hub_text)

                # Slide 14: Remove (kwasu focus) etc
                if current_num == 14:
                    inner = inner.replace('(KWASU Focus)', '')
                    inner = inner.replace('(kwasu focus)', '')
                    
                    inner = re.sub(r'Validate core loop with <strong>1,000 early users</strong> \(Students/GenZ\)\.', 
                                   'Validate core loop with 300+ waitlist signup.', inner)
                                   
                    inner = inner.replace('Refine verification ops in 1-2 wards.', 'Refine verification ops within Ilorin.')

                # Slide 18: $500k -> $50k
                if current_num == 18:
                    inner = inner.replace('$500K', '$50K')
                    inner = inner.replace('$500k', '$50k')
                    inner = inner.replace('500,000', '50,000')

                # --- HTML WRAPPING ---
                # We need to strip the outer <div class="w-[1280px]..."> wrapper from the source
                # because we are defining our own .slide-content wrapper.
                # Actually, the source has <div class="w-[1280px] ...">. 
                # If we keep it, we just need to make sure our outer wrapper handles it.
                # The script wraps `inner` in `.slide-content`.
                # If `inner` has a `w-[1280px]` div as root, we are double wrapping.
                # Let's simple apply the `slide-content` class TO the root div of `inner` if possible.
                
                # Regex replace the first div class
                if inner.startswith('<div class="w-[1280px]'):
                    inner = inner.replace('w-[1280px] min-h-[720px]', 'w-full h-full', 1)
                
                slide_html = f"""
                <div id="slide-{current_num}" class="slide {( 'active' if current_num == 1 else '' )}">
                    <div class="slide-content relative overflow-hidden flex shadow-2xl">
                        {inner}
                    </div>
                </div>
                """
                slides.append((current_num, slide_html))

    slides.sort(key=lambda x: x[0])
    
    final_html = HTML_TEMPLATE.replace('%SLIDES%', "\n".join([s[1] for s in slides]))
    final_html = final_html.replace('%CUSTOM_CSS%', "\n".join(collected_css))
    final_html = final_html.replace('%TOTAL_SLIDES%', str(len(slides)))
    
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write(final_html)
    
    print(f"Slideshow built with {len(slides)} slides.")

if __name__ == "__main__":
    main()
