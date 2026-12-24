"""Late-rabi tips (crops already sown) by drought level. Order: crop, water, fodder."""
RABI = {
 "mr": {
  "HIGH": ["ज्वारी, गहू, हरभऱ्याला उपलब्ध पाणी फक्त महत्त्वाच्या अवस्थेत (फुलोरा, दाणे भरणे) द्या.", "पिण्याचे आणि जनावरांचे पाणी आधी राखा. उन्हाळी पिकांचे नियोजन पाणी पाहूनच करा.", "कडबा आणि चारा आत्ताच साठवा."],
  "WATCH": ["पाणी देण्याआधी जमिनीतील ओल हाताने तपासा.", "आच्छादन करा आणि ठिबक किंवा तुषार वापरा.", "चाऱ्याचा साठा तपासा."],
  "MODERATE": ["पिकाच्या महत्त्वाच्या अवस्थेत पाणी द्या: गव्हाला मुकुटमुळे व फुलोरा, हरभऱ्याला फुलोरा व घाटे भरणे.", "तुषार किंवा ठिबक वापरा आणि आच्छादन करा.", "उन्हाळ्यासाठी चाऱ्याचे नियोजन करा."],
  "LOW": ["रब्बी पिकांना गरजेनुसार पाणी द्या आणि कीड तपासा.", "जास्त पाणी टाळा, विशेषतः हरभऱ्याला.", "काढणीनंतर कडबा साठवा."]},
 "hi": {
  "HIGH": ["ज्वार, गेहूं, चने को उपलब्ध पानी सिर्फ़ ज़रूरी अवस्था (फूल, दाना भरना) में दें।", "पीने और पशुओं का पानी पहले बचाएं। गर्मी की फसल पानी देखकर ही तय करें।", "चारा अभी से जमा करें।"],
  "WATCH": ["सिंचाई से पहले मिट्टी की नमी हाथ से जांचें।", "मल्चिंग करें और ड्रिप या स्प्रिंकलर अपनाएं।", "चारे का भंडार जांचें।"],
  "MODERATE": ["ज़रूरी अवस्था में सिंचाई करें: गेहूं में ताज-जड़ और फूल, चने में फूल और फली भरते समय।", "स्प्रिंकलर या ड्रिप अपनाएं और मल्चिंग करें।", "गर्मी के लिए चारे की योजना बनाएं।"],
  "LOW": ["रबी फसलों को ज़रूरत के अनुसार पानी दें और कीट जांचें।", "ज़्यादा पानी न दें, खासकर चने में।", "कटाई के बाद चारा जमा करें।"]},
 "en": {
  "HIGH": ["Give jowar, wheat and chickpea water only at key stages (flowering, grain filling).", "Protect drinking and cattle water first. Plan summer crops only if water allows.", "Store fodder now."],
  "WATCH": ["Check soil moisture by hand before watering.", "Mulch, and use drip or sprinkler.", "Check your fodder stock."],
  "MODERATE": ["Water at key stages: wheat at crown rooting and flowering, chickpea at flowering and pod filling.", "Use sprinkler or drip, and mulch.", "Plan fodder for summer."],
  "LOW": ["Water rabi crops as needed and check for pests.", "Avoid over-watering, especially chickpea.", "Store fodder after harvest."]},
}