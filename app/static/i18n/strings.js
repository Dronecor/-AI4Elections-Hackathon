/* Result Trail: interface text in Hausa (ha), Yorùbá (yo) and Igbo (ig).

   Each key is the English text exactly as the page shows it; the English stays the
   fallback, so a missing entry shows English instead of breaking.

   Placeholders: {name} is copied across unchanged (a number, a name, a code).
   {@name} is translated as well, using its own entry (a status, a field name).
   Keep every placeholder in each translation. When several patterns match, the
   one with the most fixed text wins, so order in this file does not matter.

   Orthography
   - Hausa: standard Nigerian (Kano) spelling with the hooked letters ɓ ɗ ƙ and ’y;
     tone and vowel length are not marked.
   - Yorùbá: full tone marks with the subdotted ẹ ọ ṣ.
   - Igbo: standard Igbo (Ọnwụ) spelling with the dotted ị ọ ụ ṅ; tone is not marked.

   These translations need a check by native speakers before public use. */
window.I18N_STRINGS = {

  /* ---------- shell: nav, footer, shared controls ---------- */
  "Skip to main content": { ha: "Tsallaka zuwa babban abun ciki", yo: "Fò lọ sí àkóónú pàtàkì", ig: "Gafee gaa n’isi ọdịnaya" },
  "Main": { ha: "Babban menu", yo: "Àtòjọ pàtàkì", ig: "Isi ndepụta" },
  "Result Trail home": { ha: "Shafin farko na Result Trail", yo: "Ojú-ìwé àkọ́kọ́ Result Trail", ig: "Ibe mbụ nke Result Trail" },
  "Voters": { ha: "Masu zaɓe", yo: "Olùdìbò", ig: "Ndị ntuli aka" },
  "Officials": { ha: "Jami’ai", yo: "Òṣìṣẹ́", ig: "Ndị ọrụ" },
  "Review": { ha: "Bita", yo: "Àyẹ̀wò", ig: "Nyocha" },
  "Map": { ha: "Taswira", yo: "Máàpù", ig: "Maapụ" },
  "Log out": { ha: "Fita", yo: "Jáde", ig: "Pụọ" },
  "Language": { ha: "Harshe", yo: "Èdè", ig: "Asụsụ" },
  "Change language": { ha: "Canza harshe", yo: "Yí èdè padà", ig: "Gbanwee asụsụ" },
  "A prototype for the AI4Elections Hackathon. Not an official INEC service.": {
    ha: "Samfurin gwaji ne don gasar AI4Elections Hackathon. Ba sabis na hukumar INEC ba ne.",
    yo: "Àpẹẹrẹ ìdánwò fún ìdíje AI4Elections Hackathon ni. Kì í ṣe iṣẹ́ INEC.",
    ig: "Ọ bụ ụdị nnwale maka asọmpi AI4Elections Hackathon. Ọ bụghị ọrụ INEC n’onwe ya." },
  "Close": { ha: "Rufe", yo: "Pa á dé", ig: "Mechie" },
  "admin": { ha: "mai gudanarwa", yo: "alákòóso", ig: "onye nchịkwa" },
  "senior": { ha: "babban jami’i", yo: "òṣìṣẹ́ àgbà", ig: "onye isi ọrụ" },
  "official": { ha: "jami’i", yo: "òṣìṣẹ́", ig: "onye ọrụ" },
  "Zoom in": { ha: "Ƙara girma", yo: "Sún mọ́", ig: "Mee ka ọ buo ibu" },
  "Zoom out": { ha: "Rage girma", yo: "Sún sẹ́yìn", ig: "Mee ka ọ dị obere" },
  "Directions": { ha: "Kwatance", yo: "Ìtọ́sọ́nà", ig: "Ntụziaka" },
  "Directions to {name}": { ha: "Kwatance zuwa {name}", yo: "Ìtọ́sọ́nà sí {name}", ig: "Ntụziaka gaa {name}" },
  "Details": { ha: "Bayanai", yo: "Àlàyé", ig: "Nkọwa" },
  "A JavaScript library for interactive maps": { ha: "Laburaren JavaScript don taswirori masu mu’amala", yo: "Àkójọ JavaScript fún máàpù tí a lè bá ṣiṣẹ́", ig: "Ọbá JavaScript maka maapụ ndị a na-eji emekọrịta" },
  "View": { ha: "Duba", yo: "Wò ó", ig: "Lee ya" },

  /* ---------- page titles ---------- */
  "Find your polling unit": { ha: "Nemo rumfar zaɓenka", yo: "Wá ibùdó ìdìbò rẹ", ig: "Chọta ebe ntuli aka gị" },
  "Result #{n}": { ha: "Sakamako #{n}", yo: "Èsì #{n}", ig: "Nsonaazụ #{n}" },

  /* ---------- voters: finder ---------- */
  "Find your polling unit.": { ha: "Nemo rumfar zaɓenka.", yo: "Wá ibùdó ìdìbò rẹ.", ig: "Chọta ebe ntuli aka gị." },
  "See where to vote and the results published for your unit.": {
    ha: "Duba inda za ka kaɗa ƙuri’a da sakamakon da aka wallafa na rumfarka.",
    yo: "Wo ibi tí o ti máa dìbò àti èsì tí a ti gbé jáde fún ibùdó rẹ.",
    ig: "Hụ ebe ị ga-atụ vootu na nsonaazụ e bipụtara maka ebe ntuli aka gị." },
  "State": { ha: "Jiha", yo: "Ìpínlẹ̀", ig: "Steeti" },
  "LGA": { ha: "Ƙaramar hukuma", yo: "Ìjọba ìbílẹ̀", ig: "Ọchịchị ime obodo" },
  "Ward": { ha: "Mazaɓa", yo: "Wọ́ọ̀dù", ig: "Wọọdụ" },
  "Any ward": { ha: "Kowace mazaɓa", yo: "Wọ́ọ̀dù èyíkéyìí", ig: "Wọọdụ ọ bụla" },
  "All states": { ha: "Dukkan jihohi", yo: "Gbogbo ìpínlẹ̀", ig: "Steeti niile" },
  "All LGAs": { ha: "Dukkan ƙananan hukumomi", yo: "Gbogbo ìjọba ìbílẹ̀", ig: "Ọchịchị ime obodo niile" },
  "Name or code": { ha: "Suna ko lamba", yo: "Orúkọ tàbí kóòdù", ig: "Aha ma ọ bụ koodu" },
  "Polling unit name or code": { ha: "Sunan rumfar zaɓe ko lambarta", yo: "Orúkọ tàbí kóòdù ibùdó ìdìbò", ig: "Aha ma ọ bụ koodu ebe ntuli aka" },
  "Search": { ha: "Nema", yo: "Wá a", ig: "Chọọ" },
  "Start with your state": { ha: "Fara da jiharka", yo: "Bẹ̀rẹ̀ pẹ̀lú ìpínlẹ̀ rẹ", ig: "Malite na steeti gị" },
  "Or search by polling unit name or code.": {
    ha: "Ko ka nema da sunan rumfar zaɓe ko lambarta.",
    yo: "Tàbí wá a pẹ̀lú orúkọ tàbí kóòdù ibùdó ìdìbò.",
    ig: "Ma ọ bụ chọọ site n’aha ma ọ bụ koodu ebe ntuli aka." },
  "Choose a state or type a name or code": {
    ha: "Zaɓi jiha ko ka rubuta suna ko lamba",
    yo: "Yan ìpínlẹ̀ kan tàbí kọ orúkọ tàbí kóòdù",
    ig: "Họrọ steeti ma ọ bụ dee aha ma ọ bụ koodu" },
  "Could not reach the server": { ha: "An kasa kai wa sabar", yo: "A kò lè dé ọ̀dọ̀ sáfà", ig: "Enweghị ike iru sava" },
  "No polling units found": { ha: "Ba a sami rumfar zaɓe ba", yo: "A kò rí ibùdó ìdìbò kankan", ig: "Achọtaghị ebe ntuli aka ọ bụla" },
  "Nothing matches “{q}”. Check the spelling or try another ward.": {
    ha: "Babu abin da ya dace da “{q}”. Duba rubutun ko ka gwada wata mazaɓa.",
    yo: "Kò sí ohun tó bá “{q}” mu. Ṣàyẹ̀wò bí o ṣe kọ ọ́ tàbí gbìyànjú wọ́ọ̀dù mìíràn.",
    ig: "Ọ dịghị ihe dabara na “{q}”. Lelee otú i si dee ya ma ọ bụ nwaa wọọdụ ọzọ." },
  "Try another LGA or ward.": {
    ha: "Gwada wata ƙaramar hukuma ko mazaɓa.",
    yo: "Gbìyànjú ìjọba ìbílẹ̀ tàbí wọ́ọ̀dù mìíràn.",
    ig: "Nwaa ọchịchị ime obodo ma ọ bụ wọọdụ ọzọ." },
  "{n} polling unit": { ha: "Rumfar zaɓe {n}", yo: "Ibùdó ìdìbò {n}", ig: "Ebe ntuli aka {n}" },
  "{n} polling units": { ha: "Rumfunan zaɓe {n}", yo: "Ibùdó ìdìbò {n}", ig: "Ebe ntuli aka {n}" },
  "Polling unit not found": { ha: "Ba a sami rumfar zaɓen ba", yo: "A kò rí ibùdó ìdìbò náà", ig: "Achọtaghị ebe ntuli aka ahụ" },
  "Get directions": { ha: "Sami kwatance", yo: "Gba ìtọ́sọ́nà", ig: "Nweta ntụziaka" },
  "Registered voters": { ha: "Masu zaɓe da suka yi rajista", yo: "Olùdìbò tó forúkọ sílẹ̀", ig: "Ndị debanyere aha ịtụ vootu" },

  /* ---------- voters: results ---------- */
  "Published results": { ha: "Sakamakon da aka wallafa", yo: "Èsì tí a ti gbé jáde", ig: "Nsonaazụ e bipụtara" },
  "{n} published": { ha: "An wallafa {n}", yo: "A ti gbé {n} jáde", ig: "E bipụtala {n}" },
  "No results published yet": { ha: "Ba a wallafa sakamako ba tukuna", yo: "A kò tíì gbé èsì kankan jáde", ig: "E bipụtabeghị nsonaazụ ọ bụla" },
  "Results appear here after review and approval.": {
    ha: "Sakamako zai bayyana a nan bayan an yi bita kuma an amince da shi.",
    yo: "Èsì máa hàn níbí lẹ́yìn àyẹ̀wò àti ìfọwọ́sí.",
    ig: "Nsonaazụ ga-apụta ebe a mgbe e nyochachara ma kwado ya." },
  "No result published yet": { ha: "Ba a wallafa sakamako ba tukuna", yo: "A kò tíì gbé èsì jáde", ig: "E bipụtabeghị nsonaazụ" },
  "It will appear here once it has been reviewed and approved.": {
    ha: "Zai bayyana a nan da zarar an yi masa bita kuma an amince da shi.",
    yo: "Yóò hàn níbí ní kété tí a bá ti ṣàyẹ̀wò rẹ̀ tí a sì fọwọ́ sí i.",
    ig: "Ọ ga-apụta ebe a ozugbo e nyochachara ya ma kwado ya." },
  "This result is not published": { ha: "Ba a wallafa wannan sakamako ba", yo: "A kò tíì gbé èsì yìí jáde", ig: "E bipụtaghị nsonaazụ a" },
  "Result": { ha: "Sakamako", yo: "Èsì", ig: "Nsonaazụ" },
  "Results": { ha: "Sakamako", yo: "Èsì", ig: "Nsonaazụ" },
  "No party figures were recorded.": {
    ha: "Ba a rubuta ƙuri’un jam’iyyu ba.",
    yo: "A kò kọ iye ìbò ẹgbẹ́ òṣèlú kankan sílẹ̀.",
    ig: "E deghị ọnụọgụ vootu otu ọ bụla." },
  "No party figures.": { ha: "Babu alƙaluman jam’iyyu.", yo: "Kò sí iye ìbò ẹgbẹ́ òṣèlú.", ig: "Enweghị ọnụọgụ otu." },
  "Votes": { ha: "Ƙuri’u", yo: "Ìbò", ig: "Vootu" },
  "Valid votes": { ha: "Ƙuri’u masu inganci", yo: "Ìbò tó péye", ig: "Vootu ziri ezi" },
  "Rejected votes": { ha: "Ƙuri’un da aka ƙi", yo: "Ìbò tí a kọ̀", ig: "Vootu a jụrụ" },
  "Total cast": { ha: "Jimillar ƙuri’u", yo: "Àpapọ̀ ìbò", ig: "Mkpokọta vootu" },
  "Registered": { ha: "Masu rajista", yo: "Àwọn tó forúkọ sílẹ̀", ig: "Ndị debanyere aha" },
  "accredited": { ha: "waɗanda aka tantance", yo: "àwọn tí a fàṣẹ sí", ig: "ndị a kwadoro" },
  "total valid": { ha: "ƙuri’u masu inganci", yo: "ìbò tó péye", ig: "vootu ziri ezi" },
  "Result sheet (EC8A)": { ha: "Takardar sakamako (EC8A)", yo: "Ìwé èsì (EC8A)", ig: "Akwụkwọ nsonaazụ (EC8A)" },
  "EC8A result sheet": { ha: "Takardar sakamako ta EC8A", yo: "Ìwé èsì EC8A", ig: "Akwụkwọ nsonaazụ EC8A" },
  "EC8A sheet": { ha: "Takardar EC8A", yo: "Ìwé EC8A", ig: "Akwụkwọ EC8A" },
  "2027 General Election": { ha: "Babban Zaɓen 2027", yo: "Ìdìbò Gbogbogbò 2027", ig: "Ntuli Aka Izugbe 2027" },
  "2024 Edo Governorship (sample)": { ha: "Zaɓen Gwamnan Edo 2024 (samfuri)", yo: "Ìdìbò Gómìnà Edo 2024 (àpẹẹrẹ)", ig: "Ntuli Aka Gọvanọ Edo 2024 (ihe atụ)" },

  /* ---------- voters: announcements and questions (seeded content) ---------- */
  "Announcements": { ha: "Sanarwa", yo: "Ìkéde", ig: "Ọkwa" },
  "No announcements": { ha: "Babu sanarwa", yo: "Kò sí ìkéde", ig: "Enweghị ọkwa" },
  "Questions": { ha: "Tambayoyi", yo: "Àwọn ìbéèrè", ig: "Ajụjụ" },
  "No questions yet": { ha: "Babu tambayoyi tukuna", yo: "Kò tíì sí ìbéèrè", ig: "Enwebeghị ajụjụ" },
  "Result Trail pilot": { ha: "Gwajin Result Trail", yo: "Ìgbésẹ̀ àkọ́kọ́ Result Trail", ig: "Nnwale Result Trail" },
  "Demo data is synthetic plus six real-form samples in data/ec8a_samples.": {
    ha: "Bayanan gwaji na ƙirƙira ne, tare da samfuran fom na gaske guda shida a cikin data/ec8a_samples.",
    yo: "Dátà àpẹẹrẹ jẹ́ èyí tí a ṣẹ̀dá, pẹ̀lú àpẹẹrẹ fọ́ọ̀mù gidi mẹ́fà nínú data/ec8a_samples.",
    ig: "Data ngosi bụ nke e mepụtara, gbakwunye ihe atụ isii nke fọm n’ezie dị na data/ec8a_samples." },
  "How do I find my polling unit?": {
    ha: "Ta yaya zan nemo rumfar zaɓena?",
    yo: "Báwo ni mo ṣe lè rí ibùdó ìdìbò mi?",
    ig: "Kedu ka m ga-esi chọta ebe ntuli aka m?" },
  "Use the finder with your state, LGA and ward. Your code is on your voter card.": {
    ha: "Yi amfani da mai nemo tare da jiharka, ƙaramar hukumarka da mazaɓarka. Lambarka tana kan katin zaɓenka.",
    yo: "Lo irinṣẹ́ ìwádìí pẹ̀lú ìpínlẹ̀, ìjọba ìbílẹ̀ àti wọ́ọ̀dù rẹ. Kóòdù rẹ wà lórí káàdì ìdìbò rẹ.",
    ig: "Jiri ihe nchọta ahụ were steeti, ọchịchị ime obodo na wọọdụ gị. Koodu gị dị na kaadị ntuli aka gị." },
  "How do I get directions?": {
    ha: "Ta yaya zan sami kwatance?",
    yo: "Báwo ni mo ṣe lè rí ìtọ́sọ́nà?",
    ig: "Kedu ka m ga-esi nweta ntụziaka?" },
  "Open the map, tap a polling unit marker and choose directions.": {
    ha: "Buɗe taswira, taɓa alamar rumfar zaɓe, sannan ka zaɓi kwatance.",
    yo: "Ṣí máàpù, tẹ àmì ibùdó ìdìbò kan, kí o sì yan ìtọ́sọ́nà.",
    ig: "Mepee maapụ, pịa akara ebe ntuli aka, ma họrọ ntụziaka." },
  "What does needs_review mean?": {
    ha: "Mene ne ma’anar needs_review?",
    yo: "Kí ni needs_review túmọ̀ sí?",
    ig: "Gịnị ka needs_review pụtara?" },
  "The AI or maths check flagged the sheet for a human to check.": {
    ha: "AI ko binciken lissafi ya yi wa takardar gargaɗi domin mutum ya duba ta.",
    yo: "AI tàbí àyẹ̀wò ìṣirò ti fi àmì ìkìlọ̀ sí ìwé náà kí ènìyàn lè yẹ̀ ẹ́ wò.",
    ig: "AI ma ọ bụ nlele mgbakọ dọrọ aka ná ntị maka akwụkwọ ahụ ka mmadụ lelee ya." },
  "How does Result Trail work?": {
    ha: "Yaya Result Trail ke aiki?",
    yo: "Báwo ni Result Trail ṣe ń ṣiṣẹ́?",
    ig: "Kedu ka Result Trail si arụ ọrụ?" },
  "Officials submit EC8A photos, the AI reads party votes and checks totals, a reviewer approves, then seniors publish.": {
    ha: "Jami’ai suna aika hotunan EC8A, AI yana karanta ƙuri’un jam’iyyu kuma yana duba jimilla, mai bita ya amince, sannan manyan jami’ai su wallafa.",
    yo: "Àwọn òṣìṣẹ́ máa ń fi àwòrán EC8A ránṣẹ́, AI á ka ìbò ẹgbẹ́ òṣèlú, á sì ṣàyẹ̀wò àpapọ̀, olùyẹ̀wò á fọwọ́ sí i, lẹ́yìn náà àwọn òṣìṣẹ́ àgbà á gbé e jáde.",
    ig: "Ndị ọrụ na-ezipu foto EC8A, AI na-agụ vootu otu ma lelee mkpokọta, onye nyocha na-akwado ya, mgbe ahụ ndị isi ọrụ na-ebipụta ya." },

  /* ---------- officials: sign in ---------- */
  "Sign in to submit results": { ha: "Shiga domin aika sakamako", yo: "Wọlé láti fi èsì ránṣẹ́", ig: "Banye iji zipu nsonaazụ" },
  "For polling-unit officials.": { ha: "Domin jami’an rumfunan zaɓe.", yo: "Fún àwọn òṣìṣẹ́ ibùdó ìdìbò.", ig: "Maka ndị ọrụ ebe ntuli aka." },
  "Full name": { ha: "Cikakken suna", yo: "Orúkọ kíkún", ig: "Aha zuru ezu" },
  "Email": { ha: "Imel", yo: "Í-meèlì", ig: "Email" },
  "Password": { ha: "Kalmar sirri", yo: "Ọ̀rọ̀ aṣínà", ig: "Okwuntụghe" },
  "Sign in": { ha: "Shiga", yo: "Wọlé", ig: "Banye" },
  "Signed in": { ha: "An shiga", yo: "O ti wọlé", ig: "Ị banyela" },
  "New official?": { ha: "Sabon jami’i?", yo: "Òṣìṣẹ́ tuntun?", ig: "Onye ọrụ ọhụrụ?" },
  "Create an account": { ha: "Buɗe asusu", yo: "Ṣẹ̀dá àkáǹtì", ig: "Mepụta akaụntụ" },
  "Create your account": { ha: "Buɗe asusunka", yo: "Ṣẹ̀dá àkáǹtì rẹ", ig: "Mepụta akaụntụ gị" },
  "Create account": { ha: "Buɗe asusu", yo: "Ṣẹ̀dá àkáǹtì", ig: "Mepụta akaụntụ" },
  "You’ll need verification before you can submit.": {
    ha: "Za a buƙaci tabbatar da kai kafin ka iya aikawa.",
    yo: "A gbọ́dọ̀ fìdí rẹ múlẹ̀ kí o tó lè fi nǹkan ránṣẹ́.",
    ig: "Ọ ga-adị mkpa ka e kwenye gị tupu ị nwee ike izipu." },
  "Already registered?": { ha: "Ka riga ka yi rajista?", yo: "Ṣé o ti forúkọ sílẹ̀ tẹ́lẹ̀?", ig: "Ị debanyelarị aha?" },
  "Account created": { ha: "An buɗe asusu", yo: "A ti ṣẹ̀dá àkáǹtì", ig: "E mepụtala akaụntụ" },
  "Could not create the account": { ha: "An kasa buɗe asusun", yo: "A kò lè ṣẹ̀dá àkáǹtì náà", ig: "Enweghị ike imepụta akaụntụ ahụ" },
  "Email or password is incorrect": { ha: "Imel ko kalmar sirri ba daidai ba ne", yo: "Í-meèlì tàbí ọ̀rọ̀ aṣínà kò tọ̀nà", ig: "Email ma ọ bụ okwuntụghe ezighị ezi" },

  /* ---------- officials: submit a result ---------- */
  "Submit a result.": { ha: "Aika sakamako.", yo: "Fi èsì ránṣẹ́.", ig: "Zipu nsonaazụ." },
  "Enter the figures from your EC8A sheet and attach a clear photo of it.": {
    ha: "Shigar da alƙaluman da ke kan takardar EC8A ɗinka, sannan ka haɗa hotonta mai kyau.",
    yo: "Tẹ iye tó wà lórí ìwé EC8A rẹ, kí o sì so àwòrán rẹ̀ tó mọ́ kedere mọ́ ọn.",
    ig: "Tinye ọnụọgụ ndị dị n’akwụkwọ EC8A gị, ma tinyekwa foto ya doro anya." },
  "Your account isn’t verified yet, so you can’t submit results.": {
    ha: "Ba a tabbatar da asusunka ba tukuna, don haka ba za ka iya aika sakamako ba.",
    yo: "A kò tíì fìdí àkáǹtì rẹ múlẹ̀, nítorí náà o kò lè fi èsì ránṣẹ́.",
    ig: "E kwenyebeghị akaụntụ gị, ya mere ị nweghị ike izipu nsonaazụ." },
  "Apply for verification": { ha: "Nemi tabbatarwa", yo: "Béèrè fún ìfìdímúlẹ̀", ig: "Rịọ maka nkwenye" },
  "Polling unit code": { ha: "Lambar rumfar zaɓe", yo: "Kóòdù ibùdó ìdìbò", ig: "Koodu ebe ntuli aka" },
  "Votes by party": { ha: "Ƙuri’u bisa jam’iyya", yo: "Ìbò ẹgbẹ́ òṣèlú kọ̀ọ̀kan", ig: "Vootu otu ọ bụla" },
  "EC8A photo": { ha: "Hoton EC8A", yo: "Àwòrán EC8A", ig: "Foto EC8A" },
  "Choose a photo or drop it here": { ha: "Zaɓi hoto ko ka jefa shi a nan", yo: "Yan àwòrán kan tàbí jù ú síbí", ig: "Họrọ foto ma ọ bụ tụba ya ebe a" },
  "JPG or PNG": { ha: "JPG ko PNG", yo: "JPG tàbí PNG", ig: "JPG ma ọ bụ PNG" },
  "Choose another photo to replace it": { ha: "Zaɓi wani hoto don maye gurbinsa", yo: "Yan àwòrán mìíràn láti fi rọ́pò rẹ̀", ig: "Họrọ foto ọzọ iji dochie ya" },
  "Share location": { ha: "Raba wurinka", yo: "Pín ibi tí o wà", ig: "Kesaa ebe ị nọ" },
  "Location isn’t available on this device": { ha: "Ba a samun wuri a wannan na’urar", yo: "Ẹ̀rọ yìí kò lè fi ibi tí o wà hàn", ig: "Ngwaọrụ a enweghị ike igosi ebe ị nọ" },
  "Location not shared": { ha: "Ba a raba wuri ba", yo: "A kò pín ibi tí o wà", ig: "Ekesaghị ebe ị nọ" },
  "Allow location access to share where you are": {
    ha: "Ba da izinin wuri domin raba inda kake",
    yo: "Fún un láṣẹ láti mọ ibi tí o wà kí o lè pín in",
    ig: "Kwe ka a mara ebe ị nọ iji kesaa ya" },
  "Could not get your location": { ha: "An kasa samun wurinka", yo: "A kò lè rí ibi tí o wà", ig: "Enweghị ike ịchọta ebe ị nọ" },
  "Submit result": { ha: "Aika sakamako", yo: "Fi èsì ránṣẹ́", ig: "Zipu nsonaazụ" },
  "Submitting": { ha: "Ana aikawa", yo: "À ń fi ránṣẹ́", ig: "Na-ezipu" },
  "Result #{n} submitted · {@status}": {
    ha: "An aika sakamako #{n} · {@status}",
    yo: "A ti fi èsì #{n} ránṣẹ́ · {@status}",
    ig: "E zipụla nsonaazụ #{n} · {@status}" },
  "Could not submit this result": { ha: "An kasa aika wannan sakamako", yo: "A kò lè fi èsì yìí ránṣẹ́", ig: "Enweghị ike izipu nsonaazụ a" },

  /* ---------- officials: my submissions and verification ---------- */
  "My submissions": { ha: "Abubuwan da na aika", yo: "Ohun tí mo ti fi ránṣẹ́", ig: "Ihe m zipụrụ" },
  "No submissions yet": { ha: "Babu abin da aka aika tukuna", yo: "Kò tíì sí ohun tí a fi ránṣẹ́", ig: "Enwebeghị ihe e zipụrụ" },
  "Results you submit will appear here with their review status.": {
    ha: "Sakamakon da ka aika zai bayyana a nan tare da matsayin bitarsu.",
    yo: "Èsì tí o bá fi ránṣẹ́ yóò hàn níbí pẹ̀lú ipò àyẹ̀wò wọn.",
    ig: "Nsonaazụ ị zipụrụ ga-apụta ebe a ya na ọnọdụ nyocha ha." },
  "Could not open this submission": { ha: "An kasa buɗe abin da aka aika", yo: "A kò lè ṣí ohun tí a fi ránṣẹ́ yìí", ig: "Enweghị ike imepe ihe a e zipụrụ" },
  "Your figures": { ha: "Alƙaluman ka", yo: "Iye tí o kọ", ig: "Ọnụọgụ gị" },
  "Submitted EC8A sheet": { ha: "Takardar EC8A da aka aika", yo: "Ìwé EC8A tí a fi ránṣẹ́", ig: "Akwụkwọ EC8A e zipụrụ" },
  "Verification": { ha: "Tabbatarwa", yo: "Ìfìdímúlẹ̀", ig: "Nkwenye" },
  "ID number": { ha: "Lambar shaida", yo: "Nọ́ńbà ìdánimọ̀", ig: "Nọmba njirimara" },
  "Phone": { ha: "Waya", yo: "Fóònù", ig: "Ekwentị" },
  "Assigned unit code": { ha: "Lambar rumfar da aka tura ka", yo: "Kóòdù ibùdó tí a yàn fún ọ", ig: "Koodu ebe e kenyere gị" },
  "Application sent for review": { ha: "An aika buƙatar don bita", yo: "A ti fi ìbéèrè náà ránṣẹ́ fún àyẹ̀wò", ig: "E zipụla arịrịọ ahụ maka nyocha" },
  "Check the highlighted fields": { ha: "Duba wuraren da aka haskaka", yo: "Ṣàyẹ̀wò àwọn àyè tí a sàmì sí", ig: "Lelee ebe ndị e gosipụtara" },
  "Your account is verified.": { ha: "An tabbatar da asusunka.", yo: "A ti fìdí àkáǹtì rẹ múlẹ̀.", ig: "E kwenyela akaụntụ gị." },
  "admin review": { ha: "bitar mai gudanarwa", yo: "àyẹ̀wò alákòóso", ig: "nyocha onye nchịkwa" },

  /* ---------- map ---------- */
  "Map of polling units": { ha: "Taswirar rumfunan zaɓe", yo: "Máàpù ibùdó ìdìbò", ig: "Maapụ ebe ntuli aka" },
  "Could not load polling units": { ha: "An kasa loda rumfunan zaɓe", yo: "A kò lè gbé àwọn ibùdó ìdìbò wá", ig: "Enweghị ike ibulite ebe ntuli aka" },

  /* ---------- review: sign in ---------- */
  "Review results": { ha: "Yi bitar sakamako", yo: "Ṣàyẹ̀wò èsì", ig: "Nyochaa nsonaazụ" },
  "For senior officials and administrators.": {
    ha: "Domin manyan jami’ai da masu gudanarwa.",
    yo: "Fún àwọn òṣìṣẹ́ àgbà àti alákòóso.",
    ig: "Maka ndị isi ọrụ na ndị nchịkwa." },
  "Demo admin": { ha: "Mai gudanarwa (gwaji)", yo: "Alákòóso (àpẹẹrẹ)", ig: "Onye nchịkwa (ngosi)" },
  "Demo senior": { ha: "Babban jami’i (gwaji)", yo: "Òṣìṣẹ́ àgbà (àpẹẹrẹ)", ig: "Onye isi ọrụ (ngosi)" },
  "This account can’t review results": {
    ha: "Wannan asusun ba zai iya yin bitar sakamako ba",
    yo: "Àkáǹtì yìí kò lè ṣàyẹ̀wò èsì",
    ig: "Akaụntụ a enweghị ike inyocha nsonaazụ" },

  /* ---------- review: dashboard ---------- */
  "Review.": { ha: "Bita.", yo: "Àyẹ̀wò.", ig: "Nyocha." },
  "Flags": { ha: "Gargaɗi", yo: "Àmì ìkìlọ̀", ig: "Ịdọ aka ná ntị" },
  "Flag": { ha: "Gargaɗi", yo: "Àmì ìkìlọ̀", ig: "Ịdọ aka ná ntị" },
  "Officials & map": { ha: "Jami’ai da taswira", yo: "Òṣìṣẹ́ àti máàpù", ig: "Ndị ọrụ na maapụ" },
  "Awaiting review": { ha: "Suna jiran bita", yo: "Ń dúró de àyẹ̀wò", ig: "Na-eche nyocha" },
  "Errors": { ha: "Kurakurai", yo: "Àṣìṣe", ig: "Njehie" },
  "Submissions": { ha: "Abubuwan da aka aika", yo: "Ohun tí a fi ránṣẹ́", ig: "Ihe e zipụrụ" },
  "Verification requests": { ha: "Buƙatun tabbatarwa", yo: "Ìbéèrè ìfìdímúlẹ̀", ig: "Arịrịọ nkwenye" },
  "Recent submissions": { ha: "Sabbin abubuwan da aka aika", yo: "Ohun tí a fi ránṣẹ́ láìpẹ́", ig: "Ihe e zipụrụ n’oge na-adịbeghị anya" },
  "Any status": { ha: "Kowane matsayi", yo: "Ipò èyíkéyìí", ig: "Ọnọdụ ọ bụla" },
  "Any type": { ha: "Kowane iri", yo: "Irú èyíkéyìí", ig: "Ụdị ọ bụla" },
  "Any severity": { ha: "Kowane matakin tsanani", yo: "Ìwọ̀n èyíkéyìí", ig: "Ogo ọ bụla" },
  "Unit name, code or ward": { ha: "Sunan rumfa, lamba ko mazaɓa", yo: "Orúkọ ibùdó, kóòdù tàbí wọ́ọ̀dù", ig: "Aha ebe, koodu ma ọ bụ wọọdụ" },
  "Search flags": { ha: "Nemi gargaɗi", yo: "Wá àmì ìkìlọ̀", ig: "Chọọ ịdọ aka ná ntị" },
  "Unit code": { ha: "Lambar rumfa", yo: "Kóòdù ibùdó", ig: "Koodu ebe" },
  "From date": { ha: "Daga rana", yo: "Láti ọjọ́", ig: "Site n’ụbọchị" },
  "To date": { ha: "Zuwa rana", yo: "Títí di ọjọ́", ig: "Ruo ụbọchị" },
  "Apply": { ha: "Aiwatar", yo: "Lò ó", ig: "Tinye" },
  "Reset": { ha: "Sake saiti", yo: "Pa á rẹ́", ig: "Hichapụ" },
  "Status": { ha: "Matsayi", yo: "Ipò", ig: "Ọnọdụ" },
  "Type": { ha: "Iri", yo: "Irú", ig: "Ụdị" },
  "Severity": { ha: "Tsanani", yo: "Bí ó ṣe le tó", ig: "Ogo njọ" },
  "Polling unit": { ha: "Rumfar zaɓe", yo: "Ibùdó ìdìbò", ig: "Ebe ntuli aka" },
  "Location": { ha: "Wuri", yo: "Ibi", ig: "Ebe" },
  "Raised": { ha: "Ranar gargaɗi", yo: "Ọjọ́ ìkìlọ̀", ig: "Ụbọchị e mere ya" },
  "Submitted": { ha: "An aika", yo: "A fi ránṣẹ́", ig: "E zipụrụ" },
  "Could not load flag counts": { ha: "An kasa loda adadin gargaɗi", yo: "A kò lè gbé iye àmì ìkìlọ̀ wá", ig: "Enweghị ike ibulite ọnụọgụ ịdọ aka ná ntị" },
  "Could not load result counts": { ha: "An kasa loda adadin sakamako", yo: "A kò lè gbé iye èsì wá", ig: "Enweghị ike ibulite ọnụọgụ nsonaazụ" },
  "Could not load flags": { ha: "An kasa loda gargaɗi", yo: "A kò lè gbé àwọn àmì ìkìlọ̀ wá", ig: "Enweghị ike ibulite ịdọ aka ná ntị" },
  "Could not load results": { ha: "An kasa loda sakamako", yo: "A kò lè gbé àwọn èsì wá", ig: "Enweghị ike ibulite nsonaazụ" },
  "Could not load officials and map": { ha: "An kasa loda jami’ai da taswira", yo: "A kò lè gbé àwọn òṣìṣẹ́ àti máàpù wá", ig: "Enweghị ike ibulite ndị ọrụ na maapụ" },
  "No flags": { ha: "Babu gargaɗi", yo: "Kò sí àmì ìkìlọ̀", ig: "Enweghị ịdọ aka ná ntị" },
  "Nothing matches these filters.": {
    ha: "Babu abin da ya dace da waɗannan matatun.",
    yo: "Kò sí ohun tó bá àwọn àṣàyàn wọ̀nyí mu.",
    ig: "Ọ dịghị ihe dabara na nhọrọ ndị a." },
  "Nothing needs attention right now.": {
    ha: "Babu abin da ke buƙatar kulawa a yanzu.",
    yo: "Kò sí ohun tó nílò àkíyèsí báyìí.",
    ig: "Ọ dịghị ihe chọrọ nlebara anya ugbu a." },
  "No results": { ha: "Babu sakamako", yo: "Kò sí èsì", ig: "Enweghị nsonaazụ" },
  "Submitted results will appear here.": {
    ha: "Sakamakon da aka aika zai bayyana a nan.",
    yo: "Èsì tí a fi ránṣẹ́ yóò hàn níbí.",
    ig: "Nsonaazụ e zipụrụ ga-apụta ebe a." },
  "No requests waiting": { ha: "Babu buƙatun da ke jira", yo: "Kò sí ìbéèrè tó ń dúró", ig: "Enweghị arịrịọ na-eche" },
  "New officials asking for verification appear here.": {
    ha: "Sabbin jami’an da ke neman tabbatarwa za su bayyana a nan.",
    yo: "Àwọn òṣìṣẹ́ tuntun tó ń béèrè ìfìdímúlẹ̀ yóò hàn níbí.",
    ig: "Ndị ọrụ ọhụrụ na-arịọ maka nkwenye ga-apụta ebe a." },
  "Official verified": { ha: "An tabbatar da jami’in", yo: "A ti fìdí òṣìṣẹ́ náà múlẹ̀", ig: "E kwenyela onye ọrụ ahụ" },
  "Request rejected": { ha: "An ƙi buƙatar", yo: "A ti kọ ìbéèrè náà", ig: "Ajụla arịrịọ ahụ" },
  "Could not update this request": { ha: "An kasa sabunta wannan buƙata", yo: "A kò lè ṣe àtúnṣe ìbéèrè yìí", ig: "Enweghị ike imelite arịrịọ a" },

  /* ---------- review: flag and result drawers ---------- */
  "Full page": { ha: "Cikakken shafi", yo: "Ojú-ìwé kíkún", ig: "Ibe zuru ezu" },
  "Flag #{n} ·": { ha: "Gargaɗi #{n} ·", yo: "Àmì ìkìlọ̀ #{n} ·", ig: "Ịdọ aka ná ntị #{n} ·" },
  "Could not open this flag": { ha: "An kasa buɗe wannan gargaɗi", yo: "A kò lè ṣí àmì ìkìlọ̀ yìí", ig: "Enweghị ike imepe ịdọ aka ná ntị a" },
  "Could not open this result": { ha: "An kasa buɗe wannan sakamako", yo: "A kò lè ṣí èsì yìí", ig: "Enweghị ike imepe nsonaazụ a" },
  "Field": { ha: "Fili", yo: "Àyè", ig: "Ngalaba" },
  "Expected": { ha: "Abin da ake tsammani", yo: "Ohun tí a retí", ig: "Ihe a tụrụ anya" },
  "Actual": { ha: "Ainihin abin da aka samu", yo: "Ohun tó wà", ig: "Ihe dị adị" },
  "Evidence": { ha: "Shaida", yo: "Ẹ̀rí", ig: "Ihe akaebe" },
  "Official": { ha: "Jami’i", yo: "Òṣìṣẹ́", ig: "Onye ọrụ" },
  "Election": { ha: "Zaɓe", yo: "Ìdìbò", ig: "Ntuli aka" },
  "Captured at": { ha: "Wurin ɗauka", yo: "Ibi tí a ti yà á", ig: "Ebe e sere ya" },
  "Other flags on this result": { ha: "Sauran gargaɗi a kan wannan sakamako", yo: "Àwọn àmì ìkìlọ̀ mìíràn lórí èsì yìí", ig: "Ịdọ aka ná ntị ndị ọzọ na nsonaazụ a" },
  "Official figures": { ha: "Alƙaluman jami’i", yo: "Iye tí òṣìṣẹ́ kọ", ig: "Ọnụọgụ onye ọrụ" },
  "AI reading": { ha: "Karatun AI", yo: "Ohun tí AI kà", ig: "Ihe AI gụrụ" },
  "Official vs AI reading": { ha: "Jami’i da karatun AI", yo: "Ti òṣìṣẹ́ àti ohun tí AI kà", ig: "Onye ọrụ na ihe AI gụrụ" },
  "Checks": { ha: "Bincike", yo: "Ìdánwò", ig: "Nlele" },
  "Check": { ha: "Bincike", yo: "Ìdánwò", ig: "Nlele" },
  "History": { ha: "Tarihi", yo: "Ìtàn", ig: "Akụkọ ihe mere" },
  "Party": { ha: "Jam’iyya", yo: "Ẹgbẹ́ òṣèlú", ig: "Otu" },
  "AI read": { ha: "AI ya karanta", yo: "AI kà", ig: "AI gụrụ" },
  "Confidence": { ha: "Tabbaci", yo: "Ìdánilójú", ig: "Ntụkwasị obi" },
  "No comparison available.": { ha: "Babu kwatanci.", yo: "Kò sí àfiwé.", ig: "Enweghị ntụnyere." },
  "No checks recorded.": { ha: "Ba a rubuta bincike ba.", yo: "A kò kọ ìdánwò kankan sílẹ̀.", ig: "E deghị nlele ọ bụla." },
  "No flags on this result.": { ha: "Babu gargaɗi a kan wannan sakamako.", yo: "Kò sí àmì ìkìlọ̀ lórí èsì yìí.", ig: "Enweghị ịdọ aka ná ntị na nsonaazụ a." },
  "No history yet.": { ha: "Babu tarihi tukuna.", yo: "Kò tíì sí ìtàn.", ig: "Enwebeghị akụkọ ihe mere." },
  "No image attached.": { ha: "Ba a haɗa hoto ba.", yo: "A kò so àwòrán mọ́ ọn.", ig: "Etinyeghị foto." },
  "Image file not available.": { ha: "Babu fayil ɗin hoton.", yo: "Fáìlì àwòrán náà kò sí.", ig: "Faịlụ foto ahụ adịghị." },
  "Reason (required to dismiss)": { ha: "Dalili (dole ne idan za a yi watsi)", yo: "Ìdí (ó pọn dandan kí o tó pa á tì)", ig: "Ihe kpatara ya (ọ dị mkpa iji hapụ ya)" },
  "Add a note": { ha: "Ƙara bayani", yo: "Fi àkíyèsí kún un", ig: "Tinye ndetu" },
  "Mark under review": { ha: "Sanya cikin bita", yo: "Fi sí abẹ́ àyẹ̀wò", ig: "Tinye ya na nyocha" },
  "Resolve": { ha: "Warware", yo: "Yanjú u", ig: "Dozie ya" },
  "Dismiss": { ha: "Yi watsi", yo: "Pa á tì", ig: "Hapụ ya" },
  "Mark reviewed": { ha: "Sanya an yi bita", yo: "Sàmì sí i pé a ti ṣàyẹ̀wò", ig: "Kaa ya akara na e nyochala" },
  "Approve": { ha: "Amince", yo: "Fọwọ́ sí i", ig: "Kwado" },
  "Reject": { ha: "Ƙi", yo: "Kọ̀ ọ́", ig: "Jụ" },
  "Publish": { ha: "Wallafa", yo: "Gbé e jáde", ig: "Bipụta" },
  "Unpublish": { ha: "Janye wallafa", yo: "Yọ ọ́ kúrò", ig: "Wepụ ya" },
  "Add a reason to dismiss this flag": {
    ha: "Rubuta dalili kafin a yi watsi da wannan gargaɗi",
    yo: "Kọ ìdí kí o tó pa àmì ìkìlọ̀ yìí tì",
    ig: "Dee ihe kpatara ya tupu ị hapụ ịdọ aka ná ntị a" },
  "Could not update this flag": { ha: "An kasa sabunta wannan gargaɗi", yo: "A kò lè ṣe àtúnṣe àmì ìkìlọ̀ yìí", ig: "Enweghị ike imelite ịdọ aka ná ntị a" },
  "Could not update this result": { ha: "An kasa sabunta wannan sakamako", yo: "A kò lè ṣe àtúnṣe èsì yìí", ig: "Enweghị ike imelite nsonaazụ a" },
  "Marked under review": { ha: "An sanya cikin bita", yo: "A ti fi sí abẹ́ àyẹ̀wò", ig: "Etinyela ya na nyocha" },
  "Flag resolved": { ha: "An warware gargaɗin", yo: "A ti yanjú àmì ìkìlọ̀ náà", ig: "Edoziela ịdọ aka ná ntị ahụ" },
  "Flag dismissed": { ha: "An yi watsi da gargaɗin", yo: "A ti pa àmì ìkìlọ̀ náà tì", ig: "Ahapụla ịdọ aka ná ntị ahụ" },
  "Marked reviewed": { ha: "An sanya an yi bita", yo: "A ti sàmì sí i pé a ti ṣàyẹ̀wò", ig: "Akaala ya akara na e nyochala" },
  "Result approved": { ha: "An amince da sakamakon", yo: "A ti fọwọ́ sí èsì náà", ig: "Akwadola nsonaazụ ahụ" },
  "Result rejected": { ha: "An ƙi sakamakon", yo: "A ti kọ èsì náà", ig: "Ajụla nsonaazụ ahụ" },
  "Result published": { ha: "An wallafa sakamakon", yo: "A ti gbé èsì náà jáde", ig: "E bipụtala nsonaazụ ahụ" },
  "Result unpublished": { ha: "An janye wallafar sakamakon", yo: "A ti yọ èsì náà kúrò", ig: "Ewepụla nsonaazụ ahụ" },

  /* ---------- full-page result ---------- */
  "Result not available": { ha: "Babu sakamakon", yo: "Èsì náà kò sí", ig: "Nsonaazụ ahụ adịghị" },
  "You can’t open this result": { ha: "Ba za ka iya buɗe wannan sakamako ba", yo: "O kò lè ṣí èsì yìí", ig: "Ị nweghị ike imepe nsonaazụ a" },
  "It hasn’t been published, or you need to sign in as a reviewer.": {
    ha: "Ba a wallafa shi ba, ko kuma kana buƙatar shiga a matsayin mai bita.",
    yo: "A kò tíì gbé e jáde, tàbí o ní láti wọlé gẹ́gẹ́ bí olùyẹ̀wò.",
    ig: "E bipụtabeghị ya, ma ọ bụ ị ga-abanye dị ka onye nyocha." },
  "Sign in to review": { ha: "Shiga domin yin bita", yo: "Wọlé láti ṣàyẹ̀wò", ig: "Banye iji nyochaa" },

  /* ---------- statuses (pills, filters, counts) ---------- */
  "submitted": { ha: "an aika", yo: "a ti fi ránṣẹ́", ig: "e zipụla" },
  "flagged": { ha: "an yi gargaɗi", yo: "a fi àmì ìkìlọ̀ sí i", ig: "a dọrọ aka ná ntị" },
  "reviewed": { ha: "an yi bita", yo: "a ti ṣàyẹ̀wò", ig: "e nyochala" },
  "approved": { ha: "an amince", yo: "a ti fọwọ́ sí i", ig: "akwadola" },
  "published": { ha: "an wallafa", yo: "a ti gbé e jáde", ig: "e bipụtala" },
  "rejected": { ha: "an ƙi", yo: "a ti kọ̀ ọ́", ig: "ajụla" },
  "unpublished": { ha: "an janye", yo: "a ti yọ ọ́ kúrò", ig: "ewepụla" },
  "pending review": { ha: "yana jiran bita", yo: "ó ń dúró de àyẹ̀wò", ig: "na-eche nyocha" },
  "ready for verification": { ha: "a shirye don tabbatarwa", yo: "ó ti ṣetán fún ìfìdímúlẹ̀", ig: "dị njikere maka nkwenye" },
  "needs review": { ha: "yana buƙatar bita", yo: "ó nílò àyẹ̀wò", ig: "chọrọ nyocha" },
  "under review": { ha: "ana bita", yo: "lábẹ́ àyẹ̀wò", ig: "a na-enyocha ya" },
  "open": { ha: "a buɗe", yo: "ṣí sílẹ̀", ig: "mepere emepe" },
  "investigating": { ha: "ana bincike", yo: "à ń ṣèwádìí", ig: "a na-eme nchọpụta" },
  "resolved": { ha: "an warware", yo: "a ti yanjú rẹ̀", ig: "edoziela" },
  "dismissed": { ha: "an yi watsi", yo: "a ti pa á tì", ig: "ahapụla" },
  "pending": { ha: "ana jira", yo: "ó ń dúró", ig: "na-eche" },
  "verified": { ha: "an tabbatar", yo: "a ti fìdí rẹ̀ múlẹ̀", ig: "e kwenyela" },
  "pass": { ha: "ya yi daidai", yo: "ó yege", ig: "ọ gafere" },
  "fail": { ha: "bai yi daidai ba", yo: "kò yege", ig: "ọ gafeghị" },
  "match": { ha: "sun dace", yo: "ó bá a mu", ig: "ọ dabara" },
  "mismatch": { ha: "ba su dace ba", yo: "kò bá a mu", ig: "ọ dabaghị" },
  "missing ai": { ha: "babu a karatun AI", yo: "kò sí nínú ohun tí AI kà", ig: "AI enweghị ya" },
  "missing manual": { ha: "babu a rubutun jami’i", yo: "kò sí nínú ohun tí òṣìṣẹ́ kọ", ig: "onye ọrụ edeghị ya" },
  "unknown": { ha: "ba a sani ba", yo: "a kò mọ̀", ig: "amaghị" },

  /* ---------- severity ---------- */
  "critical": { ha: "mai tsanani ƙwarai", yo: "lékenkà", ig: "dị oke njọ" },
  "high": { ha: "babba", yo: "gíga", ig: "dị elu" },
  "error": { ha: "kuskure", yo: "àṣìṣe", ig: "njehie" },
  "warning": { ha: "gargaɗi", yo: "ìkìlọ̀", ig: "ịdọ aka ná ntị" },
  "medium": { ha: "matsakaici", yo: "àárín", ig: "etiti" },
  "low": { ha: "ƙarami", yo: "kékeré", ig: "dị ala" },
  "info": { ha: "bayani", yo: "ìsọfúnni", ig: "ozi" },

  /* ---------- flag types and check names ---------- */
  "manual vs ai mismatch": { ha: "saɓani tsakanin rubutu da AI", yo: "ìyàtọ̀ láàrin ti òṣìṣẹ́ àti AI", ig: "ndịiche n’etiti onye ọrụ na AI" },
  "low ocr confidence": { ha: "ƙarancin tabbacin karatun AI", yo: "ìdánilójú kíkà tó kéré", ig: "ntụkwasị obi ọgụgụ dị ala" },
  "mathematical inconsistency": { ha: "rashin daidaiton lissafi", yo: "àìbáramu ìṣirò", ig: "mgbakọ na-adabaghị" },
  "missing information": { ha: "bayanan da suka ɓace", yo: "ìsọfúnni tó sọnù", ig: "ozi na-efu efu" },
  "missing info": { ha: "bayanan da suka ɓace", yo: "ìsọfúnni tó sọnù", ig: "ozi na-efu efu" },
  "duplicate submission": { ha: "aika iri ɗaya sau biyu", yo: "ìfiránṣẹ́ ẹ̀ẹ̀mejì", ig: "izipu ugboro abụọ" },
  "location discrepancy": { ha: "saɓanin wuri", yo: "ìyàtọ̀ ibi", ig: "ndịiche ebe" },
  "unverified official": { ha: "jami’in da ba a tabbatar ba", yo: "òṣìṣẹ́ tí a kò fìdí rẹ̀ múlẹ̀", ig: "onye ọrụ a na-ekwenyeghị" },
  "polling unit mismatch": { ha: "saɓanin rumfar zaɓe", yo: "ìyàtọ̀ ibùdó ìdìbò", ig: "ndịiche ebe ntuli aka" },
  "poor image quality": { ha: "hoton ba shi da kyau", yo: "àwòrán tí kò mọ́ dáadáa", ig: "foto adịghị mma" },
  "party votes equal valid votes": {
    ha: "ƙuri’un jam’iyyu sun yi daidai da masu inganci",
    yo: "ìbò ẹgbẹ́ òṣèlú dọ́gba pẹ̀lú ìbò tó péye",
    ig: "vootu otu hà nhata na vootu ziri ezi" },
  "ballot accounting total used": {
    ha: "lissafin jimillar takardun ƙuri’a da aka yi amfani da su",
    yo: "ìṣirò àpapọ̀ ìwé ìbò tí a lò",
    ig: "ngụkọ mkpokọta akwụkwọ vootu ejiri" },
  "ballot balance issued": { ha: "daidaiton takardun ƙuri’a da aka bayar", yo: "ìdọ́gba ìwé ìbò tí a pín", ig: "nguzozi akwụkwọ vootu e nyere" },
  "accredited le registered": {
    ha: "waɗanda aka tantance ba su fi masu rajista ba",
    yo: "àwọn tí a fàṣẹ sí kò ju àwọn tó forúkọ sílẹ̀ lọ",
    ig: "ndị a kwadoro erughị ndị debanyere aha" },
  "used le accredited": {
    ha: "waɗanda aka yi amfani da su ba su fi waɗanda aka tantance ba",
    yo: "ìwé tí a lò kò ju àwọn tí a fàṣẹ sí lọ",
    ig: "ndị ejiri erughị ndị a kwadoro" },
  "valid le accredited": {
    ha: "masu inganci ba su fi waɗanda aka tantance ba",
    yo: "ìbò tó péye kò ju àwọn tí a fàṣẹ sí lọ",
    ig: "vootu ziri ezi erughị ndị a kwadoro" },
  "missing registered": { ha: "babu adadin masu rajista", yo: "kò sí iye àwọn tó forúkọ sílẹ̀", ig: "enweghị ọnụọgụ ndị debanyere aha" },
  "missing accredited": { ha: "babu adadin waɗanda aka tantance", yo: "kò sí iye àwọn tí a fàṣẹ sí", ig: "enweghị ọnụọgụ ndị a kwadoro" },
  "missing total valid": { ha: "babu adadin ƙuri’u masu inganci", yo: "kò sí àpapọ̀ ìbò tó péye", ig: "enweghị mkpokọta vootu ziri ezi" },
  "flag accredited gt registered": {
    ha: "waɗanda aka tantance sun fi masu rajista",
    yo: "àwọn tí a fàṣẹ sí ju àwọn tó forúkọ sílẹ̀ lọ",
    ig: "ndị a kwadoro karịrị ndị debanyere aha" },
  "flag sum mismatch": { ha: "jimilla ba ta yi daidai ba", yo: "àpapọ̀ kò bá a mu", ig: "mkpokọta adabaghị" },
  "manual vs ai:{party}": { ha: "rubutu da AI: {party}", yo: "òṣìṣẹ́ àti AI: {party}", ig: "onye ọrụ na AI: {party}" },
  "ocr:{party}:{@field}": { ha: "karatun AI: {party}, {@field}", yo: "kíkà AI: {party}, {@field}", ig: "ọgụgụ AI: {party}, {@field}" },
  "vote confidence": { ha: "tabbacin ƙuri’u", yo: "ìdánilójú ìbò", ig: "ntụkwasị obi vootu" },
  "party confidence": { ha: "tabbacin sunan jam’iyya", yo: "ìdánilójú orúkọ ẹgbẹ́", ig: "ntụkwasị obi aha otu" },
  "vote count": { ha: "adadin ƙuri’u", yo: "iye ìbò", ig: "ọnụọgụ vootu" },
  "party name": { ha: "sunan jam’iyya", yo: "orúkọ ẹgbẹ́", ig: "aha otu" },
  "location:distance": { ha: "wuri: nisa", yo: "ibi: ìjìnnà", ig: "ebe: anya" },
  "image:size": { ha: "hoto: girma", yo: "àwòrán: ìtóbi", ig: "foto: nha" },
  "image:resolution": { ha: "hoto: kyan gani", yo: "àwòrán: ìpéye", ig: "foto: mkpụrụ" },
  "image:blur": { ha: "hoto: dishi-dishi", yo: "àwòrán: àìmọ́kedere", ig: "foto: edoghị anya" },

  /* ---------- history ---------- */
  "login": { ha: "shiga", yo: "ìwọlé", ig: "nbanye" },
  "register": { ha: "rajista", yo: "ìforúkọsílẹ̀", ig: "ndebanye aha" },
  "submission create": { ha: "an aika sakamako", yo: "a fi èsì ránṣẹ́", ig: "e zipụrụ nsonaazụ" },
  "submission reviewed": { ha: "an yi bitar sakamako", yo: "a ṣàyẹ̀wò èsì", ig: "e nyochara nsonaazụ" },
  "submission approved": { ha: "an amince da sakamako", yo: "a fọwọ́ sí èsì", ig: "a kwadoro nsonaazụ" },
  "submission published": { ha: "an wallafa sakamako", yo: "a gbé èsì jáde", ig: "e bipụtara nsonaazụ" },
  "submission rejected": { ha: "an ƙi sakamako", yo: "a kọ èsì", ig: "a jụrụ nsonaazụ" },
  "submission unpublished": { ha: "an janye sakamako", yo: "a yọ èsì kúrò", ig: "e wepụrụ nsonaazụ" },
  "verification apply": { ha: "neman tabbatarwa", yo: "ìbéèrè ìfìdímúlẹ̀", ig: "arịrịọ nkwenye" },

  /* ---------- messages from the server ---------- */
  "Invalid credentials": { ha: "Bayanan shiga ba daidai ba ne", yo: "Àwọn àlàyé ìwọlé kò tọ̀nà", ig: "Nkọwa nbanye ezighị ezi" },
  "Not authenticated": { ha: "Ba ka shiga ba", yo: "O kò tíì wọlé", ig: "Ị banyebeghị" },
  "Forbidden": { ha: "Ba ka da izini", yo: "O kò ní àṣẹ", ig: "Ị nweghị ikike" },
  "Account disabled": { ha: "An dakatar da asusun", yo: "A ti pa àkáǹtì náà", ig: "Agbanyụọla akaụntụ ahụ" },
  "Email already registered": { ha: "An riga an yi rajista da wannan imel", yo: "A ti forúkọ sílẹ̀ pẹ̀lú í-meèlì yìí tẹ́lẹ̀", ig: "E jirila email a debanye aha" },
  "Official access required": { ha: "Ana buƙatar damar jami’i", yo: "Ó nílò àṣẹ òṣìṣẹ́", ig: "Achọrọ ikike onye ọrụ" },
  "Official not verified": { ha: "Ba a tabbatar da jami’in ba", yo: "A kò tíì fìdí òṣìṣẹ́ náà múlẹ̀", ig: "E kwenyebeghị onye ọrụ ahụ" },
  "Official not verified — submission blocked": {
    ha: "Ba a tabbatar da jami’in ba — an hana aikawa",
    yo: "A kò tíì fìdí òṣìṣẹ́ náà múlẹ̀ — a ti dí ìfiránṣẹ́ lọ́wọ́",
    ig: "E kwenyebeghị onye ọrụ ahụ — egbochiri izipu" },
  "Official verification revoked — submission blocked": {
    ha: "An soke tabbatar da jami’in — an hana aikawa",
    yo: "A ti fagilé ìfìdímúlẹ̀ òṣìṣẹ́ náà — a ti dí ìfiránṣẹ́ lọ́wọ́",
    ig: "Akagbuola nkwenye onye ọrụ ahụ — egbochiri izipu" },
  "Official assigned to {a}, not {b}": { ha: "An tura jami’in zuwa {a}, ba {b} ba", yo: "A yan òṣìṣẹ́ náà sí {a}, kì í ṣe {b}", ig: "E kenyere onye ọrụ ahụ {a}, ọ bụghị {b}" },
  "Unsupported image type": { ha: "Ba a karɓar irin wannan hoto", yo: "A kò gba irú àwòrán yìí", ig: "Anaghị anabata ụdị foto a" },
  "Not found": { ha: "Ba a samu ba", yo: "A kò rí i", ig: "Achọtaghị ya" },
  "Flag not found": { ha: "Ba a sami gargaɗin ba", yo: "A kò rí àmì ìkìlọ̀ náà", ig: "Achọtaghị ịdọ aka ná ntị ahụ" },
  "Published result not found": { ha: "Ba a sami sakamakon da aka wallafa ba", yo: "A kò rí èsì tí a gbé jáde náà", ig: "Achọtaghị nsonaazụ e bipụtara ahụ" },
  "Invalid action": { ha: "Aikin da bai dace ba", yo: "Ìgbésẹ̀ tí kò tọ̀nà", ig: "Omume ezighị ezi" },
  "Dismissal requires a reason": { ha: "Yin watsi yana buƙatar dalili", yo: "Pípa á tì nílò ìdí", ig: "Ịhapụ ya chọrọ ihe kpatara ya" },
  "Already approved": { ha: "An riga an amince", yo: "A ti fọwọ́ sí i tẹ́lẹ̀", ig: "Akwadolarị ya" },
  "Already published": { ha: "An riga an wallafa", yo: "A ti gbé e jáde tẹ́lẹ̀", ig: "E bipụtalarị ya" },
  "Already published — cannot re-approve": {
    ha: "An riga an wallafa — ba za a iya sake amincewa ba",
    yo: "A ti gbé e jáde tẹ́lẹ̀ — a kò lè tún fọwọ́ sí i",
    ig: "E bipụtalarị ya — enweghị ike ịkwado ya ọzọ" },
  "Cannot approve from status {@s}": {
    ha: "Ba za a iya amincewa daga matsayin “{@s}” ba",
    yo: "A kò lè fọwọ́ sí i láti ipò “{@s}”",
    ig: "Enweghị ike ịkwado ya site n’ọnọdụ “{@s}”" },
  "Cannot reject a published result — unpublish first": {
    ha: "Ba za a iya ƙin sakamakon da aka wallafa ba — a janye wallafar tukuna",
    yo: "A kò lè kọ èsì tí a ti gbé jáde — kọ́kọ́ yọ ọ́ kúrò",
    ig: "Enweghị ike ịjụ nsonaazụ e bipụtara — buru ụzọ wepụ ya" },
  "Only approved submissions can be published. Current status: {@s}": {
    ha: "Sai waɗanda aka amince da su ne za a iya wallafawa. Matsayin yanzu: {@s}",
    yo: "Àwọn tí a ti fọwọ́ sí nìkan ni a lè gbé jáde. Ipò lọ́wọ́lọ́wọ́: {@s}",
    ig: "Naanị ndị akwadoro ka a ga-ebipụta. Ọnọdụ ugbu a: {@s}" },
  "Only published submissions can be unpublished": {
    ha: "Sai waɗanda aka wallafa ne za a iya janyewa",
    yo: "Àwọn tí a ti gbé jáde nìkan ni a lè yọ kúrò",
    ig: "Naanị ndị e bipụtara ka a ga-ewepụ" },
  "Only approved/reviewed can be published": {
    ha: "Sai waɗanda aka amince da su ko aka yi musu bita ne za a iya wallafawa",
    yo: "Àwọn tí a ti fọwọ́ sí tàbí tí a ti ṣàyẹ̀wò nìkan ni a lè gbé jáde",
    ig: "Naanị ndị akwadoro ma ọ bụ e nyochara ka a ga-ebipụta" },

  /* ---------- flag titles from the server ---------- */
  "Observed difference — manual vs extracted values": {
    ha: "An lura da saɓani — tsakanin abin da jami’i ya rubuta da abin da AI ya karanta",
    yo: "A ṣàkíyèsí ìyàtọ̀ — láàrin ohun tí òṣìṣẹ́ kọ àti ohun tí AI kà",
    ig: "A hụrụ ndịiche — n’etiti ihe onye ọrụ dere na ihe AI gụrụ" },
  "Low extraction confidence — requires review": {
    ha: "Ƙarancin tabbacin karatu — yana buƙatar bita",
    yo: "Ìdánilójú kíkà kéré — ó nílò àyẹ̀wò",
    ig: "Ntụkwasị obi ọgụgụ dị ala — chọrọ nyocha" },
  "Observed inconsistency in arithmetic checks — requires review": {
    ha: "An lura da rashin daidaito a binciken lissafi — yana buƙatar bita",
    yo: "A ṣàkíyèsí àìbáramu nínú ìdánwò ìṣirò — ó nílò àyẹ̀wò",
    ig: "A hụrụ ihe na-adabaghị na nlele mgbakọ — chọrọ nyocha" },
  "One or more expected fields were not found — requires review": {
    ha: "Ba a sami fili ɗaya ko fiye da ake tsammani ba — yana buƙatar bita",
    yo: "A kò rí àyè kan tàbí jù bẹ́ẹ̀ lọ tí a retí — ó nílò àyẹ̀wò",
    ig: "Achọtaghị otu ngalaba ma ọ bụ karịa a tụrụ anya ya — chọrọ nyocha" },
  "An image with the same fingerprint was previously submitted — requires review": {
    ha: "An taɓa aika hoto iri ɗaya a baya — yana buƙatar bita",
    yo: "A ti fi àwòrán kan náà ránṣẹ́ tẹ́lẹ̀ — ó nílò àyẹ̀wò",
    ig: "E zitụla otu foto ahụ na mbụ — chọrọ nyocha" },
  "Reported location differs from the registered polling-unit location — requires review": {
    ha: "Wurin da aka bayar ya bambanta da wurin rumfar zaɓe da aka yi wa rajista — yana buƙatar bita",
    yo: "Ibi tí a sọ yàtọ̀ sí ibi ibùdó ìdìbò tí a forúkọ rẹ̀ sílẹ̀ — ó nílò àyẹ̀wò",
    ig: "Ebe e kwuru dị iche na ebe e debanyere ebe ntuli aka ahụ — chọrọ nyocha" },
  "Submission from an account pending official verification — requires review": {
    ha: "Aiki daga asusun da ke jiran tabbatarwa — yana buƙatar bita",
    yo: "Ìfiránṣẹ́ láti àkáǹtì tó ń dúró de ìfìdímúlẹ̀ — ó nílò àyẹ̀wò",
    ig: "Ihe e zipụrụ site n’akaụntụ na-eche nkwenye — chọrọ nyocha" },
  "Polling-unit identifier in the extracted header differs from the submitted identifier — requires review": {
    ha: "Lambar rumfar zaɓe a kan takardar ta bambanta da wadda aka aika — yana buƙatar bita",
    yo: "Kóòdù ibùdó ìdìbò lórí ìwé náà yàtọ̀ sí èyí tí a fi ránṣẹ́ — ó nílò àyẹ̀wò",
    ig: "Koodu ebe ntuli aka dị n’isi akwụkwọ dị iche na nke e zipụrụ — chọrọ nyocha" },
  "Image quality is below the recommended threshold — requires review": {
    ha: "Ingancin hoton ya yi ƙasa da matakin da aka ba da shawara — yana buƙatar bita",
    yo: "Àwòrán náà kò dára tó ìwọ̀n tí a dábàá — ó nílò àyẹ̀wò",
    ig: "Ịdị mma foto dị n’okpuru ọkwa a tụrụ aro — chọrọ nyocha" },

  /* ---------- check messages from the server ---------- */
  "Sum of party votes should equal total valid votes.": {
    ha: "Jimillar ƙuri’un jam’iyyu ya kamata ta yi daidai da jimillar ƙuri’u masu inganci.",
    yo: "Àpapọ̀ ìbò ẹgbẹ́ òṣèlú gbọ́dọ̀ dọ́gba pẹ̀lú àpapọ̀ ìbò tó péye.",
    ig: "Mkpokọta vootu otu kwesịrị ịha nhata na mkpokọta vootu ziri ezi." },
  "Total used should equal spoiled + rejected + total valid.": {
    ha: "Jimillar da aka yi amfani da su ya kamata ta yi daidai da lalatattu + waɗanda aka ƙi + masu inganci.",
    yo: "Àpapọ̀ tí a lò gbọ́dọ̀ dọ́gba pẹ̀lú èyí tó bàjẹ́ + èyí tí a kọ̀ + àpapọ̀ tó péye.",
    ig: "Mkpokọta ejiri kwesịrị ịha nhata na ndị mebiri emebi + ndị a jụrụ + mkpokọta ziri ezi." },
  "Need spoiled, rejected, valid and used to check.": {
    ha: "Ana buƙatar lalatattu, waɗanda aka ƙi, masu inganci da waɗanda aka yi amfani da su domin a duba.",
    yo: "A nílò èyí tó bàjẹ́, èyí tí a kọ̀, èyí tó péye àti èyí tí a lò láti ṣàyẹ̀wò.",
    ig: "Achọrọ ndị mebiri emebi, ndị a jụrụ, ndị ziri ezi na ndị ejiri iji lelee." },
  "Unused + used should equal ballot papers issued.": {
    ha: "Waɗanda ba a yi amfani da su ba + waɗanda aka yi amfani da su ya kamata su yi daidai da takardun ƙuri’a da aka bayar.",
    yo: "Èyí tí a kò lò + èyí tí a lò gbọ́dọ̀ dọ́gba pẹ̀lú ìwé ìbò tí a pín.",
    ig: "Ndị ejighị + ndị ejiri kwesịrị ịha nhata na akwụkwọ vootu e nyere." },
  "Need issued, unused and used.": {
    ha: "Ana buƙatar waɗanda aka bayar, waɗanda ba a yi amfani da su ba da waɗanda aka yi amfani da su.",
    yo: "A nílò èyí tí a pín, èyí tí a kò lò àti èyí tí a lò.",
    ig: "Achọrọ ndị e nyere, ndị ejighị na ndị ejiri." },
  "Accredited does not exceed registered.": {
    ha: "Waɗanda aka tantance ba su fi masu rajista ba.",
    yo: "Àwọn tí a fàṣẹ sí kò ju àwọn tó forúkọ sílẹ̀ lọ.",
    ig: "Ndị a kwadoro erughị ndị debanyere aha." },
  "Accredited exceeds registered — flag for review.": {
    ha: "Waɗanda aka tantance sun fi masu rajista — a yi gargaɗi don bita.",
    yo: "Àwọn tí a fàṣẹ sí ju àwọn tó forúkọ sílẹ̀ lọ — fi àmì ìkìlọ̀ sí i fún àyẹ̀wò.",
    ig: "Ndị a kwadoro karịrị ndị debanyere aha — dọọ aka ná ntị maka nyocha." },
  "Missing registered or accredited.": {
    ha: "Babu adadin masu rajista ko waɗanda aka tantance.",
    yo: "Kò sí iye àwọn tó forúkọ sílẹ̀ tàbí àwọn tí a fàṣẹ sí.",
    ig: "Enweghị ọnụọgụ ndị debanyere aha ma ọ bụ ndị a kwadoro." },
  "Total used does not exceed accredited.": {
    ha: "Jimillar da aka yi amfani da su ba ta fi waɗanda aka tantance ba.",
    yo: "Àpapọ̀ tí a lò kò ju àwọn tí a fàṣẹ sí lọ.",
    ig: "Mkpokọta ejiri erughị ndị a kwadoro." },
  "Total used exceeds accredited — flag for review.": {
    ha: "Jimillar da aka yi amfani da su ta fi waɗanda aka tantance — a yi gargaɗi don bita.",
    yo: "Àpapọ̀ tí a lò ju àwọn tí a fàṣẹ sí lọ — fi àmì ìkìlọ̀ sí i fún àyẹ̀wò.",
    ig: "Mkpokọta ejiri karịrị ndị a kwadoro — dọọ aka ná ntị maka nyocha." },
  "Total valid does not exceed accredited.": {
    ha: "Jimillar masu inganci ba ta fi waɗanda aka tantance ba.",
    yo: "Àpapọ̀ ìbò tó péye kò ju àwọn tí a fàṣẹ sí lọ.",
    ig: "Mkpokọta vootu ziri ezi erughị ndị a kwadoro." },
  "Total valid exceeds accredited — flag for review.": {
    ha: "Jimillar masu inganci ta fi waɗanda aka tantance — a yi gargaɗi don bita.",
    yo: "Àpapọ̀ ìbò tó péye ju àwọn tí a fàṣẹ sí lọ — fi àmì ìkìlọ̀ sí i fún àyẹ̀wò.",
    ig: "Mkpokọta vootu ziri ezi karịrị ndị a kwadoro — dọọ aka ná ntị maka nyocha." },
  "No party results extracted": { ha: "Ba a karanta sakamakon jam’iyyu ba", yo: "A kò kà èsì ẹgbẹ́ òṣèlú kankan", ig: "A gụghị nsonaazụ otu ọ bụla" },

  /* ---------- flag headings: the server cuts a flag message at its first colon ---------- */
  "Observed difference for {party}": { ha: "An lura da saɓani a {party}", yo: "A ṣàkíyèsí ìyàtọ̀ fún {party}", ig: "A hụrụ ndịiche maka {party}" },
  "Check '{@c}' observed inconsistency": { ha: "Bincike ‘{@c}’ ya lura da rashin daidaito", yo: "Ìdánwò ‘{@c}’ ṣàkíyèsí àìbáramu", ig: "Nlele ‘{@c}’ hụrụ ihe na-adabaghị" },
  "Required field is missing or not extracted": { ha: "Fili mai muhimmanci ya ɓace ko ba a karanta shi ba", yo: "Àyè pàtàkì kan sọnù tàbí a kò kà á", ig: "Ngalaba dị mkpa na-efu ma ọ bụ a gụghị ya" },
  "Missing field": { ha: "Fili ya ɓace", yo: "Àyè kan sọnù", ig: "Ngalaba na-efu" },
  "Image failed validation": { ha: "Hoton bai wuce tantancewa ba", yo: "Àwòrán náà kò yege ìdánwò", ig: "Foto ahụ agafeghị nlele" },

  /* ---------- field names and values shown with a flag ---------- */
  "missing:{@f}": { ha: "ya ɓace: {@f}", yo: "ó sọnù: {@f}", ig: "na-efu: {@f}" },
  "party results": { ha: "sakamakon jam’iyyu", yo: "èsì ẹgbẹ́ òṣèlú", ig: "nsonaazụ otu" },
  "duplicate:image hash": { ha: "maimaitawa: alamar hoto", yo: "ẹ̀dà: àmì àwòrán", ig: "oyiri: akara foto" },
  "present": { ha: "akwai", yo: "ó wà", ig: "ọ dị" },
  "missing": { ha: "babu", yo: "kò sí", ig: "enweghị" },
  "unique": { ha: "ba a maimaita ba", yo: "aláìlẹ́gbẹ́", ig: "pụrụ iche" },
  "within {d}m": { ha: "cikin mita {d}", yo: "láàrin mítà {d}", ig: "n’ime mita {d}" },

  /* ---------- seeded demo review notes ---------- */
  "[SYNTHETIC] Approved for demo — ready for publication": {
    ha: "[NA GWAJI] An amince don nunawa — a shirye don wallafawa",
    yo: "[ÀPẸẸRẸ] A fọwọ́ sí i fún ìfihàn — ó ti ṣetán láti gbé jáde",
    ig: "[NGOSI] Akwadoro ya maka ngosi — ọ dị njikere ka e bipụta ya" },
  "[SYNTHETIC] Published demo result — visible to voters": {
    ha: "[NA GWAJI] Sakamakon gwaji da aka wallafa — masu zaɓe suna iya gani",
    yo: "[ÀPẸẸRẸ] Èsì àpẹẹrẹ tí a gbé jáde — àwọn olùdìbò lè rí i",
    ig: "[NGOSI] Nsonaazụ ngosi e bipụtara — ndị ntuli aka nwere ike ịhụ ya" },
  "· {@note}": { ha: "· {@note}", yo: "· {@note}", ig: "· {@note}" },

  /* ---------- flag descriptions from the server ---------- */
  "Observed difference for {party}: submitted {a} differs from extracted {b} — requires review.": {
    ha: "An lura da saɓani a {party}: an rubuta {a} amma AI ya karanta {b} — yana buƙatar bita.",
    yo: "A ṣàkíyèsí ìyàtọ̀ fún {party}: a kọ {a} ṣùgbọ́n AI kà {b} — ó nílò àyẹ̀wò.",
    ig: "A hụrụ ndịiche maka {party}: e dere {a} mana AI gụrụ {b} — chọrọ nyocha." },
  "Party {party} present in submitted data but not in extracted data — requires review.": {
    ha: "Jam’iyyar {party} tana cikin bayanan da aka aika amma ba ta cikin karatun AI — yana buƙatar bita.",
    yo: "Ẹgbẹ́ {party} wà nínú ohun tí a fi ránṣẹ́ ṣùgbọ́n kò sí nínú ohun tí AI kà — ó nílò àyẹ̀wò.",
    ig: "Otu {party} dị n’ihe e zipụrụ mana ọ dịghị n’ihe AI gụrụ — chọrọ nyocha." },
  "Party {party} present in extracted data but not in submitted data — requires review.": {
    ha: "Jam’iyyar {party} tana cikin karatun AI amma ba ta cikin bayanan da aka aika — yana buƙatar bita.",
    yo: "Ẹgbẹ́ {party} wà nínú ohun tí AI kà ṣùgbọ́n kò sí nínú ohun tí a fi ránṣẹ́ — ó nílò àyẹ̀wò.",
    ig: "Otu {party} dị n’ihe AI gụrụ mana ọ dịghị n’ihe e zipụrụ — chọrọ nyocha." },
  "Low confidence for {@field} of '{party}' ({a} below {b}) — requires review.": {
    ha: "Ƙarancin tabbaci a {@field} na ‘{party}’ ({a} ƙasa da {b}) — yana buƙatar bita.",
    yo: "Ìdánilójú kéré fún {@field} ‘{party}’ ({a} kéré sí {b}) — ó nílò àyẹ̀wò.",
    ig: "Ntụkwasị obi dị ala maka {@field} nke ‘{party}’ ({a} dị n’okpuru {b}) — chọrọ nyocha." },
  "Low confidence for accounting field '{f}' ({a}) — requires review.": {
    ha: "Ƙarancin tabbaci a filin lissafi ‘{f}’ ({a}) — yana buƙatar bita.",
    yo: "Ìdánilójú kéré fún àyè ìṣirò ‘{f}’ ({a}) — ó nílò àyẹ̀wò.",
    ig: "Ntụkwasị obi dị ala maka ngalaba ngụkọ ‘{f}’ ({a}) — chọrọ nyocha." },
  "Check '{@c}' observed inconsistency: {@msg} Expected {e}, observed {a} — requires review.": {
    ha: "Bincike ‘{@c}’ ya lura da rashin daidaito: {@msg} Ana tsammani {e}, an samu {a} — yana buƙatar bita.",
    yo: "Ìdánwò ‘{@c}’ ṣàkíyèsí àìbáramu: {@msg} A retí {e}, a rí {a} — ó nílò àyẹ̀wò.",
    ig: "Nlele ‘{@c}’ hụrụ ihe na-adabaghị: {@msg} A tụrụ anya {e}, a hụrụ {a} — chọrọ nyocha." },
  "Required field is missing or not extracted: party results — requires review.": {
    ha: "Fili mai muhimmanci ya ɓace ko ba a karanta shi ba: sakamakon jam’iyyu — yana buƙatar bita.",
    yo: "Àyè pàtàkì kan sọnù tàbí a kò kà á: èsì ẹgbẹ́ òṣèlú — ó nílò àyẹ̀wò.",
    ig: "Ngalaba dị mkpa na-efu ma ọ bụ a gụghị ya: nsonaazụ otu — chọrọ nyocha." },
  "Extracted data contains no party results — field not extracted or unreadable — requires review.": {
    ha: "Karatun AI bai ƙunshi sakamakon jam’iyyu ba — ba a karanta filin ba ko bai karantu ba — yana buƙatar bita.",
    yo: "Ohun tí AI kà kò ní èsì ẹgbẹ́ òṣèlú kankan — a kò kà àyè náà tàbí kò ṣeé kà — ó nílò àyẹ̀wò.",
    ig: "Ihe AI gụrụ enweghị nsonaazụ otu ọ bụla — a gụghị ngalaba ahụ ma ọ bụ ọ naghị agụ agụ — chọrọ nyocha." },
  "Missing field: {@m} — requires review.": {
    ha: "Fili ya ɓace: {@m} — yana buƙatar bita.",
    yo: "Àyè kan sọnù: {@m} — ó nílò àyẹ̀wò.",
    ig: "Ngalaba na-efu: {@m} — chọrọ nyocha." },
  "An image with the same fingerprint as submission #{n} was previously submitted — requires review.": {
    ha: "An taɓa aika hoto iri ɗaya da na aiki #{n} a baya — yana buƙatar bita.",
    yo: "A ti fi àwòrán kan náà pẹ̀lú ti ìfiránṣẹ́ #{n} ránṣẹ́ tẹ́lẹ̀ — ó nílò àyẹ̀wò.",
    ig: "E zitụla otu foto ahụ dị ka nke e zipụrụ #{n} na mbụ — chọrọ nyocha." },
  "Reported location {d} m from registered polling-unit location (threshold {t} m) — requires review.": {
    ha: "Wurin da aka bayar yana nisan mita {d} daga wurin rumfar zaɓe (iyaka mita {t}) — yana buƙatar bita.",
    yo: "Ibi tí a sọ jìnnà sí ibùdó ìdìbò náà ní mítà {d} (ààlà jẹ́ mítà {t}) — ó nílò àyẹ̀wò.",
    ig: "Ebe e kwuru dị mita {d} site n’ebe ntuli aka e debanyere aha (oke bụ mita {t}) — chọrọ nyocha." },
  "Submission by account pending official verification ({email}) — requires review.": {
    ha: "Aiki daga asusun da ke jiran tabbatarwa ({email}) — yana buƙatar bita.",
    yo: "Ìfiránṣẹ́ láti àkáǹtì tó ń dúró de ìfìdímúlẹ̀ ({email}) — ó nílò àyẹ̀wò.",
    ig: "Ihe e zipụrụ site n’akaụntụ na-eche nkwenye ({email}) — chọrọ nyocha." },
  "Official assigned to {a} submitted for {b} — requires review.": {
    ha: "Jami’in da aka tura {a} ya aika don {b} — yana buƙatar bita.",
    yo: "Òṣìṣẹ́ tí a yàn sí {a} fi èsì ránṣẹ́ fún {b} — ó nílò àyẹ̀wò.",
    ig: "Onye ọrụ e kenyere {a} zipụrụ maka {b} — chọrọ nyocha." },
  "Polling-unit identifier in extracted header ({a}) differs from submitted ({b}) — requires review.": {
    ha: "Lambar rumfar zaɓe a kan takardar ({a}) ta bambanta da wadda aka aika ({b}) — yana buƙatar bita.",
    yo: "Kóòdù ibùdó ìdìbò lórí ìwé náà ({a}) yàtọ̀ sí èyí tí a fi ránṣẹ́ ({b}) — ó nílò àyẹ̀wò.",
    ig: "Koodu ebe ntuli aka dị n’isi akwụkwọ ({a}) dị iche na nke e zipụrụ ({b}) — chọrọ nyocha." },
  "No EC8A image uploaded — image quality cannot be verified — requires review.": {
    ha: "Ba a ɗora hoton EC8A ba — ba za a iya tabbatar da ingancin hoto ba — yana buƙatar bita.",
    yo: "A kò gbé àwòrán EC8A sókè — a kò lè yẹ dídára àwòrán wò — ó nílò àyẹ̀wò.",
    ig: "E bugoghị foto EC8A — enweghị ike ịlele ịdị mma foto — chọrọ nyocha." },
  "Image file small ({n} bytes) — may be incomplete or low quality — requires review.": {
    ha: "Fayil ɗin hoton ƙarami ne (baiti {n}) — watakila bai cika ba ko ingancinsa ya yi ƙasa — yana buƙatar bita.",
    yo: "Fáìlì àwòrán náà kéré (báìtì {n}) — ó lè má pé tàbí kí ó má dára — ó nílò àyẹ̀wò.",
    ig: "Faịlụ foto ahụ pere mpe (baịtị {n}) — o nwere ike ọ zuchaghị ma ọ bụ ịdị mma ya dị ala — chọrọ nyocha." },
  "Image resolution low ({w}x{h}, short side {s} px below {m} px) — requires review.": {
    ha: "Girman hoton ya yi ƙasa ({w}x{h}, gajeren gefe {s} px ƙasa da {m} px) — yana buƙatar bita.",
    yo: "Ìpéye àwòrán kéré ({w}x{h}, ẹ̀gbẹ́ kúkúrú {s} px kéré sí {m} px) — ó nílò àyẹ̀wò.",
    ig: "Mkpụrụ foto dị ala ({w}x{h}, akụkụ dị mkpụmkpụ {s} px dị n’okpuru {m} px) — chọrọ nyocha." },
  "Image appears blurred (variance {v} below {t}) — requires review.": {
    ha: "Hoton yana dishi-dishi (bambanci {v} ƙasa da {t}) — yana buƙatar bita.",
    yo: "Àwòrán náà kò mọ́ kedere (ìyàtọ̀ {v} kéré sí {t}) — ó nílò àyẹ̀wò.",
    ig: "Foto ahụ edoghị anya (ndịiche {v} dị n’okpuru {t}) — chọrọ nyocha." },
  "Image failed validation: {r} — requires review.": {
    ha: "Hoton bai wuce tantancewa ba: {r} — yana buƙatar bita.",
    yo: "Àwòrán náà kò yege ìdánwò: {r} — ó nílò àyẹ̀wò.",
    ig: "Foto ahụ agafeghị nlele: {r} — chọrọ nyocha." },

  /* ---------- find my polling unit (voter card lookup) ---------- */
  "Use the details on your voter card, or look up any polling unit by area.": {
    ha: "Yi amfani da bayanan da ke kan katin zaɓenka, ko ka nemi kowace rumfar zaɓe ta yanki.",
    yo: "Lo àwọn àlàyé tó wà lórí káàdì ìdìbò rẹ, tàbí wá ibùdó ìdìbò èyíkéyìí ní àgbègbè rẹ̀.",
    ig: "Jiri nkọwa dị na kaadị ntuli aka gị, ma ọ bụ chọọ ebe ntuli aka ọ bụla site na mpaghara." },
  "How to find your polling unit": { ha: "Yadda za ka nemo rumfar zaɓenka", yo: "Bí o ṣe lè wá ibùdó ìdìbò rẹ", ig: "Otu ị ga-esi chọta ebe ntuli aka gị" },
  "Use my voter card": { ha: "Yi amfani da katin zaɓena", yo: "Lo káàdì ìdìbò mi", ig: "Jiri kaadị ntuli aka m" },
  "Search by area": { ha: "Nema ta yanki", yo: "Wá a ní àgbègbè", ig: "Chọọ site na mpaghara" },
  "Surname": { ha: "Sunan mahaifi", yo: "Orúkọ ìdílé", ig: "Aha nna" },
  "Confirm it with": { ha: "Tabbatar ta amfani da", yo: "Jẹ́rìí sí i pẹ̀lú", ig: "Kwado ya site na" },
  "VIN": { ha: "VIN", yo: "VIN", ig: "VIN" },
  "Date of birth": { ha: "Ranar haihuwa", yo: "Ọjọ́ ìbí", ig: "Ụbọchị ọmụmụ" },
  "Voter identification number (VIN)": { ha: "Lambar tantance mai zaɓe (VIN)", yo: "Nọ́ńbà ìdánimọ̀ olùdìbò (VIN)", ig: "Nọmba njirimara onye ntuli aka (VIN)" },
  "19 letters and numbers, printed after “VIN” on the front of your voter card.": {
    ha: "Haruffa da lambobi 19, da aka buga bayan “VIN” a gaban katin zaɓenka.",
    yo: "Lẹ́tà àti nọ́ńbà 19, tí a tẹ̀ lẹ́yìn “VIN” ní iwájú káàdì ìdìbò rẹ.",
    ig: "Mkpụrụedemede na nọmba 19, e biri ozugbo “VIN” gasịrị n’ihu kaadị ntuli aka gị." },
  "Choose your state": { ha: "Zaɓi jiharka", yo: "Yan ìpínlẹ̀ rẹ", ig: "Họrọ steeti gị" },
  "Find my polling unit": { ha: "Nemo rumfar zaɓena", yo: "Wá ibùdó ìdìbò mi", ig: "Chọta ebe ntuli aka m" },
  "Try a demo voter": { ha: "Gwada da mai zaɓe na gwaji", yo: "Gbìyànjú pẹ̀lú olùdìbò àpẹẹrẹ", ig: "Nwalee onye ntuli aka nlereanya" },
  "This prototype searches a made-up voter register. What you type is used for this search only and is not saved.": {
    ha: "Wannan samfurin gwaji yana bincike a cikin rajistar masu zaɓe ta ƙage. Abin da ka rubuta ana amfani da shi ne don wannan bincike kawai, kuma ba a adana shi.",
    yo: "Àpẹẹrẹ ìdánwò yìí ń wá nínú ìwé orúkọ olùdìbò àròsọ. Ohun tí o tẹ̀ ni a ń lò fún ìwádìí yìí nìkan, a kò sì fi pamọ́.",
    ig: "Ụdị nnwale a na-achọ n’ime ndekọ aha ndị ntuli aka e chepụtara echepụta. Ihe ị pịnyere bụ naanị maka nchọ a, a naghị echekwa ya." },
  "Enter your surname as it is on your voter card": {
    ha: "Shigar da sunan mahaifinka kamar yadda yake a katin zaɓenka",
    yo: "Tẹ orúkọ ìdílé rẹ gẹ́gẹ́ bí ó ṣe wà lórí káàdì ìdìbò rẹ",
    ig: "Tinye aha nna gị dịka o dị na kaadị ntuli aka gị" },
  "A VIN has 19 letters and numbers": { ha: "VIN yana da haruffa da lambobi 19", yo: "VIN ní lẹ́tà àti nọ́ńbà 19", ig: "VIN nwere mkpụrụedemede na nọmba 19" },
  "Enter your date of birth": { ha: "Shigar da ranar haihuwarka", yo: "Tẹ ọjọ́ ìbí rẹ", ig: "Tinye ụbọchị ọmụmụ gị" },
  "Choose the state where you registered": { ha: "Zaɓi jihar da ka yi rajista", yo: "Yan ìpínlẹ̀ tí o ti forúkọ sílẹ̀", ig: "Họrọ steeti ebe i debanyere aha" },
  "Check your details and try again": { ha: "Duba bayananka ka sake gwadawa", yo: "Ṣàyẹ̀wò àlàyé rẹ kí o sì tún gbìyànjú", ig: "Lelee nkọwa gị ma nwaa ọzọ" },
  "No voter record matches these details. Check them against your voter card.": {
    ha: "Babu bayanan mai zaɓe da suka dace da waɗannan bayanai. Ka kwatanta su da katin zaɓenka.",
    yo: "Kò sí àkọsílẹ̀ olùdìbò tó bá àwọn àlàyé yìí mu. Fi wọ́n wé èyí tó wà lórí káàdì ìdìbò rẹ.",
    ig: "Enweghị ndekọ onye ntuli aka kwekọrọ na nkọwa ndị a. Tụnyere ha na kaadị ntuli aka gị." },
  "More than one voter matches. Use the VIN on your voter card instead.": {
    ha: "Masu zaɓe fiye da ɗaya sun dace. Ka yi amfani da VIN da ke kan katin zaɓenka maimakon haka.",
    yo: "Ó ju olùdìbò kan lọ tó bá a mu. Lo VIN tó wà lórí káàdì ìdìbò rẹ dípò rẹ̀.",
    ig: "Ihe karịrị otu onye ntuli aka kwekọrọ. Jiri VIN dị na kaadị ntuli aka gị kama." },
  "Too many lookups. Wait a minute and try again.": {
    ha: "Bincike ya yi yawa. Jira minti ɗaya sannan ka sake gwadawa.",
    yo: "Ìwádìí ti pọ̀ jù. Dúró fún ìṣẹ́jú kan kí o sì tún gbìyànjú.",
    ig: "Nchọ adịla ọtụtụ. Chere otu nkeji ma nwaa ọzọ." },
  "Add your VIN, or your date of birth and state": {
    ha: "Ƙara VIN ɗinka, ko ranar haihuwarka da jiharka",
    yo: "Fi VIN rẹ kún un, tàbí ọjọ́ ìbí rẹ àti ìpínlẹ̀ rẹ",
    ig: "Tinye VIN gị, ma ọ bụ ụbọchị ọmụmụ gị na steeti gị" },
  "Your polling unit": { ha: "Rumfar zaɓenka", yo: "Ibùdó ìdìbò rẹ", ig: "Ebe ntuli aka gị" },
  "Registered to {name}": { ha: "An yi rajista da sunan {name}", yo: "Orúkọ tí a fi forúkọ sílẹ̀: {name}", ig: "Edebanyere n’aha {name}" },
  "Track this polling unit": { ha: "Bibiyi wannan rumfar zaɓe", yo: "Tẹ̀lé ibùdó ìdìbò yìí", ig: "Soro ebe ntuli aka a" },
  "Save on this phone": { ha: "Adana a wannan wayar", yo: "Fi pamọ́ sórí fóònù yìí", ig: "Chekwaa na ekwentị a" },
  "Saved on this phone": { ha: "An adana a wannan wayar", yo: "A ti fi pamọ́ sórí fóònù yìí", ig: "Echekwara na ekwentị a" },
  "Removed from this phone": { ha: "An cire daga wannan wayar", yo: "A ti yọ ọ́ kúrò lórí fóònù yìí", ig: "Ewepụla ya na ekwentị a" },
  "Not you?": { ha: "Ba kai ba ne?", yo: "Kì í ṣe ìwọ?", ig: "Ọ bụghị gị?" },
  "Check your details and search again": { ha: "Duba bayananka ka sake nema", yo: "Ṣàyẹ̀wò àlàyé rẹ kí o sì tún wá a", ig: "Lelee nkọwa gị ma chọọ ọzọ" },
  "Track": { ha: "Bibiya", yo: "Tẹ̀lé e", ig: "Soro" },

  /* ---------- track a polling unit ---------- */
  "Track polling unit": { ha: "Bibiyi rumfar zaɓe", yo: "Tẹ̀lé ibùdó ìdìbò", ig: "Soro ebe ntuli aka" },
  "Tracking polling unit": { ha: "Ana bibiyar rumfar zaɓe", yo: "À ń tẹ̀lé ibùdó ìdìbò", ig: "A na-eso ebe ntuli aka" },
  "Share": { ha: "Raba", yo: "Pín in", ig: "Kesaa" },
  "Link copied": { ha: "An kwafi mahaɗin", yo: "A ti da ìjápọ̀ kọ", ig: "E depụtala njikọ ahụ" },
  "Could not copy the link": { ha: "An kasa kwafin mahaɗin", yo: "A kò lè da ìjápọ̀ náà kọ", ig: "Enweghị ike idepụta njikọ ahụ" },
  "Refreshes every minute": { ha: "Yana sabuntawa kowane minti", yo: "Ó ń ṣe àtúnṣe ní ìṣẹ́jú kọ̀ọ̀kan", ig: "Ọ na-emelite kwa nkeji" },
  "Updated": { ha: "An sabunta", yo: "Àtúnṣe ìkẹyìn:", ig: "Emelitere" },
  "Result sheet submitted": { ha: "An aika takardar sakamako", yo: "A ti fi ìwé èsì ránṣẹ́", ig: "E zipụla akwụkwọ nsonaazụ" },
  "An official uploaded the EC8A result sheet from this polling unit.": {
    ha: "Wani jami’i ya ɗora takardar sakamako ta EC8A daga wannan rumfar zaɓe.",
    yo: "Òṣìṣẹ́ kan ti gbé ìwé èsì EC8A láti ibùdó ìdìbò yìí sókè.",
    ig: "Onye ọrụ bulitere akwụkwọ nsonaazụ EC8A si ebe ntuli aka a." },
  "Checked automatically": { ha: "An duba ta atomatik", yo: "A ti ṣàyẹ̀wò rẹ̀ láìfọwọ́yí", ig: "Enyochara ya na-akpaghị aka" },
  "The sheet was read and its figures checked for errors.": {
    ha: "An karanta takardar kuma an duba alkaluman ta ko akwai kuskure.",
    yo: "A ti ka ìwé náà, a sì ti ṣàyẹ̀wò àwọn iye inú rẹ̀ fún àṣìṣe.",
    ig: "Agụọla akwụkwọ ahụ ma nyochaa ọnụọgụ ya maka mmejọ." },
  "Reviewed by an officer": { ha: "Jami’i ya yi bita", yo: "Òṣìṣẹ́ kan ṣàyẹ̀wò rẹ̀", ig: "Onye ọrụ nyochara ya" },
  "An officer compares the figures with the sheet.": {
    ha: "Jami’i yana kwatanta alkaluman da takardar.",
    yo: "Òṣìṣẹ́ kan ń fi àwọn iye wé ìwé náà.",
    ig: "Onye ọrụ na-atụnyere ọnụọgụ ndị ahụ na akwụkwọ ahụ." },
  "An officer is checking it now.": { ha: "Wani jami’i yana duba ta yanzu.", yo: "Òṣìṣẹ́ kan ń ṣàyẹ̀wò rẹ̀ báyìí.", ig: "Onye ọrụ na-enyocha ya ugbu a." },
  "Approved": { ha: "An amince", yo: "A ti fọwọ́ sí i", ig: "Akwadola" },
  "The figures were confirmed.": { ha: "An tabbatar da alkaluman.", yo: "A ti fìdí àwọn iye náà múlẹ̀.", ig: "Ekwenyela ọnụọgụ ndị ahụ." },
  "Published": { ha: "An wallafa", yo: "A ti gbé e jáde", ig: "E bipụtala" },
  "Anyone can now see the figures.": { ha: "Yanzu kowa zai iya ganin alkaluman.", yo: "Ẹnikẹ́ni lè rí àwọn iye náà báyìí.", ig: "Onye ọ bụla nwere ike ịhụ ọnụọgụ ndị ahụ ugbu a." },
  "Waiting for a result": { ha: "Ana jiran sakamako", yo: "À ń dúró de èsì", ig: "A na-eche nsonaazụ" },
  "No result sheet has been sent from this polling unit yet. This page updates when one arrives.": {
    ha: "Ba a aiko da takardar sakamako daga wannan rumfar zaɓe ba tukuna. Wannan shafin zai sabunta idan ta iso.",
    yo: "A kò tíì fi ìwé èsì ránṣẹ́ láti ibùdó ìdìbò yìí. Ojú-ìwé yìí yóò ṣe àtúnṣe nígbà tí ó bá dé.",
    ig: "E zitabeghị akwụkwọ nsonaazụ site na ebe ntuli aka a. Ibe a ga-emelite mgbe ọ rutere." },
  "Being reviewed": { ha: "Ana bita", yo: "À ń ṣàyẹ̀wò rẹ̀", ig: "A na-enyocha ya" },
  "The result sheet is in. The figures appear here once it is approved and published.": {
    ha: "Takardar sakamakon ta iso. Alkaluman za su bayyana a nan da zarar an amince da ita kuma an wallafa ta.",
    yo: "Ìwé èsì náà ti dé. Àwọn iye náà yóò hàn níbí ní kété tí a bá fọwọ́ sí i tí a sì gbé e jáde.",
    ig: "Akwụkwọ nsonaazụ ahụ abatala. Ọnụọgụ ndị ahụ ga-apụta ebe a ozugbo akwadoro ya ma bipụta ya." },
  "Approved, not yet published": { ha: "An amince, ba a wallafa ba tukuna", yo: "A ti fọwọ́ sí i, a kò tíì gbé e jáde", ig: "Akwadola ya, e bipụtabeghị ya" },
  "The figures appear here as soon as they are published.": {
    ha: "Alkaluman za su bayyana a nan da zarar an wallafa su.",
    yo: "Àwọn iye náà yóò hàn níbí ní kété tí a bá gbé wọn jáde.",
    ig: "Ọnụọgụ ndị ahụ ga-apụta ebe a ozugbo e bipụtara ha." },
  "Sent back for correction": { ha: "An mayar domin gyara", yo: "A dá a padà fún àtúnṣe", ig: "Ezighachila ya maka mmezi" },
  "The result sheet was returned to the official to correct and send again.": {
    ha: "An mayar da takardar sakamakon ga jami’in don ya gyara ya sake aikowa.",
    yo: "A dá ìwé èsì náà padà sọ́dọ̀ òṣìṣẹ́ náà láti ṣàtúnṣe rẹ̀ kí ó sì tún fi ránṣẹ́.",
    ig: "Ezighachiri akwụkwọ nsonaazụ ahụ onye ọrụ ahụ ka o mezie ya ma zipụ ya ọzọ." },
  "The official needs to correct the sheet and send it again.": {
    ha: "Jami’in yana buƙatar ya gyara takardar ya sake aikowa.",
    yo: "Òṣìṣẹ́ náà ní láti ṣàtúnṣe ìwé náà kí ó sì tún fi ránṣẹ́.",
    ig: "Onye ọrụ ahụ kwesịrị imezi akwụkwọ ahụ ma zipụ ya ọzọ." },
  "These figures were checked and approved before publication.": {
    ha: "An duba waɗannan alkaluman kuma an amince da su kafin a wallafa su.",
    yo: "A ṣàyẹ̀wò àwọn iye yìí, a sì fọwọ́ sí wọn kí a tó gbé wọn jáde.",
    ig: "Enyochara ọnụọgụ ndị a ma kwado ha tupu e bipụta ha." },
  "Done": { ha: "An gama", yo: "Ó ti parí", ig: "Emechala" },
  "In progress": { ha: "Ana kan aiki", yo: "Ó ń lọ lọ́wọ́", ig: "Ọ na-aga n’ihu" },
  "Sent back": { ha: "An mayar", yo: "A dá a padà", ig: "Ezighachila" },
  "Not yet": { ha: "Ba tukuna", yo: "Kò tíì", ig: "Ọ bụbeghị" },
  "No figures yet": { ha: "Babu alkaluma tukuna", yo: "Kò sí iye kankan síbẹ̀", ig: "Enweghị ọnụọgụ ugbu a" },
  "Figures are shown only after the result has been reviewed and published.": {
    ha: "Ana nuna alkaluma ne kawai bayan an yi wa sakamakon bita kuma an wallafa shi.",
    yo: "Àwọn iye máa ń hàn kìkì lẹ́yìn tí a bá ti ṣàyẹ̀wò èsì náà tí a sì ti gbé e jáde.",
    ig: "A na-egosi ọnụọgụ naanị mgbe e nyochachara nsonaazụ ahụ ma bipụta ya." },
  "Nothing to track here": { ha: "Babu abin bibiya a nan", yo: "Kò sí nǹkan láti tẹ̀lé níbí", ig: "Ọ dịghị ihe a ga-eso ebe a" },
  "Check the code, or find your polling unit from your voter card.": {
    ha: "Duba lambar, ko ka nemo rumfar zaɓenka ta katin zaɓenka.",
    yo: "Ṣàyẹ̀wò kóòdù náà, tàbí wá ibùdó ìdìbò rẹ láti inú káàdì ìdìbò rẹ.",
    ig: "Lelee koodu ahụ, ma ọ bụ chọta ebe ntuli aka gị site na kaadị ntuli aka gị." },
  "Check your connection and reload the page.": {
    ha: "Duba hanyar sadarwarka ka sake loda shafin.",
    yo: "Ṣàyẹ̀wò ìsopọ̀ rẹ kí o sì tún ojú-ìwé náà gbé wọlé.",
    ig: "Lelee njikọ gị ma bugharịa ibe ahụ ọzọ." },

  /* ---------- catch-alls ---------- */
  "{@m} (missing value)": { ha: "{@m} (babu ƙima)", yo: "{@m} (iye kò sí)", ig: "{@m} (enweghị uru)" },
  "{@m} — requires review.": { ha: "{@m} — yana buƙatar bita.", yo: "{@m} — ó nílò àyẹ̀wò.", ig: "{@m} — chọrọ nyocha." },
  "Missing {@k}.": { ha: "Babu adadin {@k}.", yo: "Kò sí iye {@k}.", ig: "Enweghị ọnụọgụ {@k}." },
  "Missing {@k}": { ha: "Babu adadin {@k}", yo: "Kò sí iye {@k}", ig: "Enweghị ọnụọgụ {@k}" },
  "{c} · {@a} → {@b}": { ha: "{c} · {@a} → {@b}", yo: "{c} · {@a} → {@b}", ig: "{c} · {@a} → {@b}" },
  "{@a} → {@b}": { ha: "{@a} → {@b}", yo: "{@a} → {@b}", ig: "{@a} → {@b}" },
};
