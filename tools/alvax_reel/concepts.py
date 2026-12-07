"""AlvaX "Design Yourself" Instagram reels: the stories they rotate through.

Scene kinds:
  ai      -> a cinematic AI picture ("prompt")
  mockup  -> the real AlvaX hoodie photo with a sample design printed in its real print area
             ("design": text + optional AI "emblem"; "pair": two colours side by side)
  screen  -> a real screenshot of alvaxpress.store/design ("step": product | design | review)
  cta     -> the end card (logo, alvaxpress.store/design, comment CUSTOM)
Voice text uses *stars* for the yellow keywords. People in AI pictures are always seen from behind.
"""

CTA_TEXT = "अभी अपना डिज़ाइन बनाइए, *alvaxpress dot store* पर। कैश ऑन डिलीवरी भी है।"

CONCEPTS = [
    {"id": "papa", "thumb": "पापा के लिए\n*ख़ास हुडी*", "hook": "पापा का बर्थडे? इस बार गिफ़्ट हो सिर्फ़ उनके लिए।",
     "caption": "पापा का बर्थडे? 🎂 इस बार गिफ़्ट हो सिर्फ़ उनके लिए.\nYour photo. Your words. Their hoodie.",
     "scenes": [
         {"kind": "ai", "text": "पापा का बर्थडे है, और गिफ़्ट फिर से वही *घड़ी या शर्ट*?",
          "prompt": "a teenage Indian girl seen from behind hiding a wrapped gift box behind her back, her father reading a newspaper on a sofa in a cosy living room, warm evening light",
          "fx": [{"type": "label", "text": "Gift idea"}]},
         {"kind": "mockup", "text": "इस बार दीजिए ऐसा *हुडी*, जो सिर्फ़ उन्हीं के लिए बना हो।",
          "design": {"text": "WORLD'S BEST PAPA", "emblem": "a bold vintage badge illustration with a crown and a star, t-shirt print design, flat colours"},
          "color": 1, "fx": [{"type": "label", "text": "AlvaX Zip Hoodie"}]},
         {"kind": "screen", "step": "design", "text": "आपकी *फ़ोटो*, आपके *शब्द*। हमारी वेबसाइट पर ख़ुद डिज़ाइन कीजिए।",
          "fx": [{"type": "label", "text": "Step 1 · Design"}]},
         {"kind": "screen", "step": "review", "text": "प्रिंट से पहले ही *मॉकअप* में देख लीजिए, कैसा दिखेगा।",
          "fx": [{"type": "label", "text": "Step 2 · Mockup"}]},
         {"kind": "ai", "text": "और जब पापा इसे पहनेंगे, तो वो *मुस्कान* देखने लायक होगी।",
          "prompt": "an Indian father seen from behind wearing a dark hoodie with a printed design on the back, hugging his daughter, birthday balloons, warm home light"},
         {"kind": "cta", "text": CTA_TEXT, "fx": [{"type": "stamp", "text": "COD"}]}]},

    {"id": "couple", "thumb": "मैचिंग\n*हुडी*", "hook": "एनिवर्सरी आ रही है? गुलाब तो सब देते हैं।",
     "caption": "Anniversary coming? 💑 गुलाब तो सब देते हैं.\nMatching hoodies with your own line, your date, your photo.",
     "scenes": [
         {"kind": "ai", "text": "*एनिवर्सरी* आ रही है? गुलाब तो सब देते हैं।",
          "prompt": "a young Indian couple seen from behind sitting on a hilltop at sunset sharing earphones, city lights far below, romantic warm light",
          "fx": [{"type": "label", "text": "Gift idea"}]},
         {"kind": "mockup", "text": "इस बार दीजिए *मैचिंग हुडी*, उस पर आपकी अपनी लाइन।",
          "pair": [{"color": 1, "design": {"text": "HIS"}}, {"color": 0, "design": {"text": "HERS"}}],
          "fx": [{"type": "label", "text": "His & Hers"}]},
         {"kind": "screen", "step": "design", "text": "अपनी फ़ोटो या कोई *ख़ास तारीख़* डालिए, जैसे पहली मुलाक़ात की।",
          "fx": [{"type": "label", "text": "Step 1 · Design"}]},
         {"kind": "ai", "text": "एक गिफ़्ट, जो हर बार पहनने पर वो दिन *याद* दिलाएगा।",
          "prompt": "a couple seen from behind walking on a beach at dusk holding hands, both wearing hoodies with printed designs on the back, golden light"},
         {"kind": "cta", "text": CTA_TEXT, "fx": [{"type": "stamp", "text": "COD"}]}]},

    {"id": "team", "thumb": "टीम का नाम\n*पीठ पर*", "hook": "कॉलेज फ़ेस्ट, जिम ग्रुप या ऑफ़िस टीम?",
     "caption": "College fest, gym squad or office team? 🔥\nएक जैसी टीम हुडी, पीछे आपकी टीम का नाम. No minimum order.",
     "scenes": [
         {"kind": "ai", "text": "*कॉलेज फ़ेस्ट*, जिम ग्रुप या ऑफ़िस टीम?",
          "prompt": "a group of Indian college students seen from behind cheering in front of a festival stage, colourful lights and confetti, energetic",
          "fx": [{"type": "label", "text": "Team hoodies"}]},
         {"kind": "mockup", "text": "सबके लिए एक जैसी *टीम हुडी*, पीछे आपकी टीम का नाम।",
          "design": {"text": "SQUAD 2026", "emblem": "a fierce wolf head with lightning, bold sports team logo illustration, t-shirt print design, flat colours"},
          "color": 2},
         {"kind": "ai", "text": "और ख़ास बात, *कोई मिनिमम ऑर्डर नहीं*। एक पीस भी, सौ भी।",
          "prompt": "a row of friends seen from behind wearing matching navy hoodies with printed team designs on the back, standing on a sports field at golden hour",
          "fx": [{"type": "stamp", "text": "NO MINIMUM"}]},
         {"kind": "screen", "step": "design", "text": "डिज़ाइन एक बार बनाइए, और *हर किसी का साइज़* अलग चुनिए।",
          "fx": [{"type": "label", "text": "S · M · L · XL · XXL"}]},
         {"kind": "cta", "text": "ऑर्डर कीजिए *alvaxpress dot store* पर। बड़े ऑर्डर के लिए कमेंट कीजिए *BULK*।",
          "fx": [{"type": "stamp", "text": "BULK"}]}]},

    {"id": "pet", "thumb": "आपका पेट\n*आपके हुडी पर*", "hook": "आपका पेट आपकी जान है, है ना?",
     "caption": "Your pet = your heart 🐶❤️\nउसकी फ़ोटो रखिए अपने हुडी पर. Free background removal while you design.",
     "scenes": [
         {"kind": "ai", "text": "आपका *पेट* आपकी जान है, है ना?",
          "prompt": "a happy golden retriever dog sitting on a sofa wearing a tiny party hat, cosy living room, soft warm light, cinematic",
          "fx": [{"type": "label", "text": "Pet lovers"}]},
         {"kind": "mockup", "text": "तो उसकी फ़ोटो रखिए *अपने हुडी पर*।",
          "design": {"text": "MY BEST FRIEND", "emblem": "a cute watercolor illustration of a golden retriever dog face, t-shirt print design"},
          "color": 1},
         {"kind": "screen", "step": "design", "text": "फ़ोटो अपलोड कीजिए, और *बैकग्राउंड हटाइए, बिल्कुल फ़्री*।",
          "fx": [{"type": "label", "text": "Free background removal"}]},
         {"kind": "ai", "text": "अब वो हर जगह *आपके साथ*।",
          "prompt": "a person seen from behind wearing a hoodie with a dog illustration printed on the back, walking a golden retriever in a park at sunrise"},
         {"kind": "cta", "text": CTA_TEXT, "fx": [{"type": "stamp", "text": "COD"}]}]},

    {"id": "pod", "thumb": "सिर्फ़ 1 पीस?\n*हाँ, बनेगा*", "hook": "प्रिंट ऑन डिमांड क्या होता है?",
     "caption": "Print on demand = made only for YOU 🖨️\nOrder 1 piece with your own design. No minimum, no waste. DTF print. COD available.",
     "scenes": [
         {"kind": "ai", "text": "बड़े ब्रांड हज़ारों कपड़े *पहले ही बना लेते हैं*, चाहे कोई ख़रीदे या नहीं।",
          "prompt": "a huge warehouse with tall piles of folded unsold t-shirts up to the ceiling, dim light, dust in the air, wasteful mood",
          "fx": [{"type": "label", "text": "Old way"}]},
         {"kind": "ai", "text": "*प्रिंट ऑन डिमांड* में उल्टा होता है। आपका ऑर्डर आता है, तभी आपका पीस छपता है।",
          "prompt": "a modern film printer printing a colourful design in a clean small print studio, close-up, warm light, no text",
          "fx": [{"type": "label", "text": "Print on demand"}]},
         {"kind": "mockup", "text": "यानी आप *सिर्फ़ एक पीस* भी ऑर्डर कर सकते हैं, अपने डिज़ाइन के साथ।",
          "design": {"text": "ONE OF ONE", "emblem": "a bold geometric number one inside a circle badge, streetwear t-shirt print design, flat colours"},
          "color": 1, "fx": [{"type": "counter", "from": 0, "to": 1, "unit": "PIECE"}]},
         {"kind": "ai", "text": "प्रिंट होता है *डीटीएफ* तकनीक से, गहरे रंग और लंबे समय तक टिकने वाला।",
          "prompt": "a heat press machine pressing a vivid print onto a black hoodie, a little steam, close-up, studio light",
          "fx": [{"type": "label", "text": "DTF print"}]},
         {"kind": "cta", "text": CTA_TEXT, "fx": [{"type": "stamp", "text": "COD"}]}]},

    {"id": "how", "thumb": "20 सेकंड में\n*अपना डिज़ाइन*", "hook": "बीस सेकंड में अपना हुडी डिज़ाइन कीजिए।",
     "caption": "Design your own hoodie in 20 seconds ⏱️\n1. Pick colour & size 2. Upload photo or add text 3. See the mockup 4. Order with UPI or COD",
     "scenes": [
         {"kind": "screen", "step": "product", "text": "बीस सेकंड में अपना हुडी डिज़ाइन कीजिए। पहले *रंग और साइज़* चुनिए।",
          "fx": [{"type": "label", "text": "Step 1"}]},
         {"kind": "screen", "step": "design", "text": "फिर *फ़ोटो अपलोड* कीजिए या *टेक्स्ट* लिखिए। उंगलियों से छोटा-बड़ा कीजिए।",
          "fx": [{"type": "label", "text": "Step 2"}]},
         {"kind": "screen", "step": "review", "text": "अब *मॉकअप* देखिए, आगे और पीछे दोनों तरफ़।",
          "fx": [{"type": "label", "text": "Step 3"}]},
         {"kind": "mockup", "text": "और ऑर्डर कीजिए, *यूपीआई या कैश ऑन डिलीवरी* से।",
          "design": {"text": "MADE BY ME", "emblem": "a bold hand-drawn paint splash star, streetwear t-shirt print design, red and white"},
          "color": 1, "fx": [{"type": "label", "text": "Step 4"}, {"type": "stamp", "text": "COD"}]},
         {"kind": "cta", "text": "शुरू कीजिए *alvaxpress dot store* पर।"}]},

    {"id": "faith", "thumb": "Faith. Fit.\n*Fearless.*", "hook": "Faith. Fit. Fearless. यही है अलवाएक्स।",
     "caption": "Faith. Fit. Fearless. 🦁\nअपना मंत्र अपनी पीठ पर लिखिए. Design your own AlvaX hoodie.",
     "scenes": [
         {"kind": "ai", "text": "*Faith. Fit. Fearless.* यही है अलवाएक्स।",
          "prompt": "a man seen from behind training with heavy battle ropes in a dark gym, dramatic red light, sweat and dust, cinematic",
          "fx": [{"type": "label", "text": "AlvaX"}]},
         {"kind": "mockup", "text": "अपना *मंत्र* अपनी पीठ पर लिखिए।",
          "design": {"text": "FAITH. FIT. FEARLESS.", "emblem": "a bold lion head line-art illustration, t-shirt print design, black and red"},
          "color": 0},
         {"kind": "screen", "step": "design", "text": "कोई भी *फ़ॉन्ट*, कोई भी रंग, आपकी अपनी लाइन।",
          "fx": [{"type": "label", "text": "Your words"}]},
         {"kind": "ai", "text": "क्योंकि आपकी *कहानी* किसी और जैसी नहीं।",
          "prompt": "a woman seen from behind running up stadium steps at sunrise wearing a black hoodie with a printed design on the back, determined"},
         {"kind": "cta", "text": CTA_TEXT, "fx": [{"type": "stamp", "text": "COD"}]}]},
]
