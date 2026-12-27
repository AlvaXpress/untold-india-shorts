"""Tunnel through the Earth. vo and cap have the same word count on each line.
Facts: ~19-21 min to the centre, 38-42 min across, over 8 km/s (Live Science / Klotz 2015); core ~5,200 C, deepest hole 12,263 m (IFLScience);
India's antipodes are open Pacific except about Easter Island (27.1 S 109.4 W <-> 27.1 N 70.6 E); with air you end up at the centre (arXiv 1606.01852)."""
VOICE, RATE = "hi-IN-MadhurNeural", "+14%"
LINES = [
    ("a", "अगर धरती के आर पार सुरंग खोद दें,", "Agar DHARTI ke aar paar surang khod dein,"),
    ("b", "और आप उसमें कूद जाओ, तो क्या होगा?", "aur aap usme kood jao, to kya hoga?"),
    ("c", "गिरते गिरते आपकी रफ़्तार हो जाएगी, अट्ठाईस हज़ार किलोमीटर प्रति घंटे से भी ज़्यादा!", "Girte girte aapki raftaar ho jayegi, 28 hazaar kilometre prati ghante se bhi zyada!"),
    ("d", "और करीब बीस मिनट में, आप धरती के बीचों बीच!", "Aur kareeb 20 minute mein, aap dharti ke beechon beech!"),
    ("e", "पर वहाँ है पाँच हज़ार डिग्री से ज़्यादा गर्मी, लगभग सूरज की सतह जितनी!", "Par wahan hai 5 hazaar degree se zyada garmi, lagbhag sooraj ki satah jitni!"),
    ("f", "मान लो आप बच गए, तो रुकोगे नहीं, सीधे दूसरी तरफ़ निकलोगे!", "Maan lo aap bach gaye, to rukoge nahi, seedhe doosri taraf nikloge!"),
    ("g", "और इंडिया के ठीक दूसरी तरफ़, लगभग पूरा समुद्र है!", "Aur INDIA ke theek doosri taraf, lagbhag poora samundar hai!"),
    ("h", "यानी छपाक! और फिर वापस नीचे।", "Yaani chhapaak! Aur phir wapas neeche."),
    ("i", "हवा ना हो, तो ये झूला चलता ही रहेगा।", "Hawa na ho, to ye jhoola chalta hi rahega."),
    ("j", "पर असल में हवा आपको धीमा कर देगी, और आप बीच में अटक जाओगे!", "Par asal mein hawa aapko dheema kar degi, aur aap beech mein atak jaoge!"),
    ("k", "वैसे इंसान आज तक, सिर्फ़ बारह किलोमीटर ही खोद पाया है!", "Waise insaan aaj tak, sirf 12 kilometre hi khod paya hai!"),
    ("l", "ऐसे ही मज़ेदार फैक्ट्स के लिए, ये बटन दबाओ!", "Aise hi mazedaar facts ke liye, ye button dabao!"),
]
for _i, _v, _c in LINES:
    assert len(_v.split()) == len(_c.split()), _i
