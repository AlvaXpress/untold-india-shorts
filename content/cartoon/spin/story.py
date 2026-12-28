"""Earth stops spinning. vo and cap have the same word count on each line.
Facts: equator 1,674 km/h (Universe Today, Space.com, Science Notes), so 1,480-1,570 km/h at 20-28 N in India (x cos latitude); loose things and
air keep going in the direction of the spin = east; strongest tornado winds are near 480 km/h, a third of that; half a year of day and of night and
oceans moving to the poles (Universe Today, Science Notes); no natural force could stop it (Space.com); days grow about 1.7 ms a century (Scientific American)."""
VOICE, RATE = "hi-IN-MadhurNeural", "+14%"
LINES = [
    ("a", "अगर धरती अचानक घूमना बंद कर दे,", "Agar DHARTI achanak ghoomna band kar de,"),
    ("b", "तो सिर्फ़ एक सेकंड में क्या होगा?", "to sirf 1 second mein kya hoga?"),
    ("c", "अभी इंडिया, करीब पंद्रह सौ किलोमीटर प्रति घंटे से घूम रहा है!", "Abhi INDIA, kareeb 15 sau kilometre prati ghante se ghoom raha hai!"),
    ("d", "धरती रुकी, पर आप नहीं!", "Dharti ruki, par AAP nahi!"),
    ("e", "आप, गाड़ियाँ, और घर, सब पूरब की तरफ़ उड़ जाओगे!", "Aap, gaadiyan, aur ghar, sab POORAB ki taraf ud jaoge!"),
    ("f", "हवा भी नहीं रुकेगी, सबसे तेज़ तूफ़ान से कई गुना तेज़!", "HAWA bhi nahi rukegi, sabse tez toofan se kai guna tez!"),
    ("g", "समुद्र का पानी, शहरों पर चढ़ जाएगा!", "SAMUNDAR ka paani, shehron par chadh jayega!"),
    ("h", "फिर छह महीने दिन, और छह महीने रात!", "Phir 6 mahine DIN, aur 6 mahine RAAT!"),
    ("i", "और धीरे धीरे समुद्र, दोनों ध्रुवों की तरफ़ बह जाएँगे!", "Aur dheere dheere samundar, dono DHRUVON ki taraf beh jayenge!"),
    ("j", "पर डरो मत, धरती को रोकने वाली कोई कुदरती ताक़त है ही नहीं!", "Par DARO MAT, dharti ko rokne wali koi kudrati taaqat hai hi nahi!"),
    ("k", "हाँ, सौ साल में दिन करीब दो मिलीसेकंड लंबा होता है!", "Haan, 100 saal mein din kareeb 2 MILLISECOND lamba hota hai!"),
    ("l", "ऐसे ही मज़ेदार फैक्ट्स के लिए, ये बटन दबाओ!", "Aise hi mazedaar facts ke liye, ye button dabao!"),
]
for _i, _v, _c in LINES:
    assert len(_v.split()) == len(_c.split()), _i
