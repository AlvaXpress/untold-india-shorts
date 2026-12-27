"""Car falls into water. vo and cap have the same word count on each line.
Facts: about a minute to get out, belt - window - children - out, don't phone first, don't wait for the car to fill, electric windows work at first,
strike a corner of a side window, not the windscreen (Giesbrecht survey PMC6545703, NPR 2024, AAA 2019). Door force: half a metre of water
on a 1 m wide door = 125 kg, 0.8 m = 320 kg (own sum, 1/2 rho g h^2 w)."""
VOICE, RATE = "hi-IN-MadhurNeural", "+14%"
LINES = [
    ("a", "अगर आपकी गाड़ी पानी में गिर जाए,", "Agar aapki GAADI paani mein gir jaye,"),
    ("b", "तो क्या आप बच पाओगे?", "to kya aap bach paoge?"),
    ("c", "गाड़ी तुरंत नहीं डूबती, पर आपके पास सिर्फ़ एक मिनट है!", "Gaadi turant nahi doobti, par aapke paas sirf 1 minute hai!"),
    ("d", "दरवाज़ा खोलोगे? नहीं खुलेगा! बाहर पानी का दबाव, सैकड़ों किलो का है!", "Darwaza khologe? Nahi khulega! Bahar paani ka dabaav, saikdon kilo ka hai!"),
    ("e", "फ़ोन मत लगाओ! मदद आने तक बहुत देर हो जाएगी।", "Phone mat lagao! Madad aane tak bahut der ho jayegi."),
    ("f", "सबसे पहले, सीट बेल्ट खोलो!", "Sabse pehle, SEAT BELT kholo!"),
    ("g", "फिर तुरंत खिड़की नीचे करो, पावर विंडो भी शुरू में चलती है!", "Phir turant KHIDKI neeche karo, power window bhi shuru mein chalti hai!"),
    ("h", "ना खुले, तो साइड के शीशे का कोना तोड़ो, सामने वाला नहीं!", "Na khule, to side ke sheeshe ka kona todo, saamne wala nahi!"),
    ("i", "पहले बच्चों को निकालो, फिर खुद निकलो!", "Pehle BACHCHON ko nikaalo, phir khud niklo!"),
    ("j", "गाड़ी भरने का इंतज़ार मत करो, ये फ़िल्मी आइडिया है!", "Gaadi bharne ka intezaar mat karo, ye filmy idea hai!"),
    ("k", "याद रखो: बेल्ट, खिड़की, बच्चे, बाहर!", "Yaad rakho: BELT, KHIDKI, BACHCHE, BAHAR!"),
    ("l", "ऐसे ही काम के फैक्ट्स के लिए, ये बटन दबाओ!", "Aise hi kaam ke facts ke liye, ye button dabao!"),
]
for _i, _v, _c in LINES:
    assert len(_v.split()) == len(_c.split()), _i
