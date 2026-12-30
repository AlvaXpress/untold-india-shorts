"""The Moon disappears. vo and cap have the same word count on each line.
Facts: tides about a third of today's, nights much darker, owls and lions hunt worse while rodents do better, tilt could swing from no seasons to extreme
seasons and ice ages over some hundred thousand years (Popular Science; Royal Museums Greenwich); newly hatched turtles use the Moon's light to find the sea,
tides less than half (Astronomy magazine); the Moon drifts away about 3.8 cm (an inch and a half) a year (Space.com; NASA says about an inch)."""
VOICE, RATE = "hi-IN-MadhurNeural", "+14%"
LINES = [
    ("a", "सोचो, आज रात चाँद अचानक ग़ायब हो जाए!", "Socho, aaj raat CHAAND achanak gayab ho jaye!"),
    ("b", "तो धरती पर क्या होगा?", "To dharti par kya hoga?"),
    ("c", "सबसे पहले, रातें घुप्प अंधेरी हो जाएँगी!", "Sabse pehle, raatein GHUPP ANDHERI ho jayengi!"),
    ("d", "उल्लू और शेर, शिकार ढूँढते रह जाएँगे, और चूहे पार्टी करेंगे!", "ULLU aur SHER, shikaar dhoondhte reh jayenge, aur CHOOHE party karenge!"),
    ("e", "समुद्र का ज्वार, घटकर करीब एक तिहाई रह जाएगा!", "SAMUNDAR ka jwaar, ghatkar kareeb EK TIHAAI reh jayega!"),
    ("f", "कछुए के बच्चे, चाँद की रोशनी से समुद्र ढूँढते हैं, वो रास्ता भूल जाएँगे!", "KACHHUE ke bachche, chaand ki roshni se samundar dhoondhte hain, wo RAASTA bhool jayenge!"),
    ("g", "चाँद धरती का झुकाव सँभाले रखता है, वो गया, तो धरती डगमगाएगी!", "Chaand dharti ka JHUKAAV sambhale rakhta hai, wo gaya, to dharti DAGMAGAYEGI!"),
    ("h", "लाखों साल बाद, कहीं भयंकर गर्मी, कहीं बर्फ़ ही बर्फ़!", "Laakhon saal baad, kahin bhayankar GARMI, kahin BARF hi barf!"),
    ("i", "पर डरो मत, चाँद अचानक ग़ायब नहीं होगा!", "Par DARO MAT, chaand achanak gayab nahi hoga!"),
    ("j", "बस हर साल, करीब चार सेंटीमीटर दूर खिसक रहा है!", "Bas har saal, kareeb 4 CENTIMETRE door khisak raha hai!"),
    ("k", "तो आज रात, चाँद को थैंक यू ज़रूर बोलना!", "To aaj raat, chaand ko THANK YOU zaroor bolna!"),
    ("l", "ऐसे ही मज़ेदार फैक्ट्स के लिए, ये बटन दबाओ!", "Aise hi mazedaar facts ke liye, ye button dabao!"),
]
for _i, _v, _c in LINES:
    assert len(_v.split()) == len(_c.split()), _i
