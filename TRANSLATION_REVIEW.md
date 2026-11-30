# TRANSLATION_REVIEW.md
# New user-facing strings needing expert KN/HI review.
# Format: phase | key | EN | KN (machine) | HI (machine)

## Phase 1 — detect-v2 / pipeline

| Phase | Key | EN | KN | HI |
|---|---|---|---|---|
| 1 | model_unavailable | Disease detection model is temporarily unavailable. Please try again later. | ರೋಗ ಪತ್ತೆ ಮಾಡ್ಲ್ ತಾತ್ಕಾಲಿಕವಾಗಿ ಲಭ್ಯವಿಲ್ಲ. ದಯವಿಟ್ಟು ನಂತರ ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ. | रोग जाँच मॉडल अस्थायी रूप से अनुपलब्ध है। कृपया बाद में पुनः प्रयास करें। |
| 1 | retake_prompt | Please retake the photo — the image is too blurry, dark, or small. | ದಯವಿಟ್ಟು ಫೋಟೋ ಮತ್ತೆ ತೆಗೆಯಿರಿ — ಚಿತ್ರ ತುಂಬಾ ಮಸುಕು, ಕತ್ತಲೆ ಅಥವಾ ಚಿಕ್ಕದಾಗಿದೆ. | कृपया फ़ोटो फिर से लें — छवि बहुत धुंधली, अंधेरी या छोटी है। |
| 1 | not_silkworm | No silkworm detected in the image. Please upload a silkworm photo. | ಚಿತ್ರದಲ್ಲಿ ರೇಷ್ಮೆ ಹುಳು ಕಂಡುಬಂದಿಲ್ಲ. ದಯವಿಟ್ಟು ರೇಷ್ಮೆ ಹುಳದ ಫೋಟೋ ಅಪ್ಲೋಡ್ ಮಾಡಿ. | छवि में कोई रेशमकीट नहीं मिला। कृपया रेशमकीट की फ़ोटो अपलोड करें। |

## Phase 2 — Auto disease + precautions

| Phase | Key | EN | KN | HI |
|---|---|---|---|---|
| 2 | confirm_symptoms | 🔍 Confirm with symptoms (Optional) | 🔍 ಲಕ್ಷಣಗಳೊಂದಿಗೆ ದೃಢೀಕರಿಸಿ (ಐಚ್ಛಿಕ) | 🔍 लक्षणों से पुष्टि करें (वैकल्पिक) |
| 2 | confirm_symptoms_sub | Select any visible symptoms to refine this diagnosis: | ರೋಗನಿರ್ಣಯವನ್ನು ಸುಧಾರಿಸಲು ಗೋಚರಿಸುವ ಲಕ್ಷಣಗಳನ್ನು ಆಯ್ಕೆಮಾಡಿ: | निदान को और सटीक करने के लिए दिखाई देने वाले लक्षण चुनें: |
| 2 | possible_disease_title | ⚠️ Possible Disease (Not Confirmed): | ⚠️ ಸಂಭಾವ್ಯ ರೋಗ (ದೃಢಪಟ್ಟಿಲ್ಲ): | ⚠️ संभावित रोग (पुष्टि नहीं हुई): |
| 2 | alternatives_label | Other possibilities: | ಇತರ ಸಾಧ್ಯತೆಗಳು: | अन्य संभावनाएं: |
| 2 | precautions_label | 🛡️ Recommended Precautions: | 🛡️ ಶಿಫಾರಸು ಮಾಡಲಾದ ಮುನ್ನೆಚ್ಚರಿಕೆಗಳು: | 🛡️ अनुशंसित सावधानियां: |
| 2 | disclaimer_text | ⚠️ Possible diagnosis, not confirmed. Consult your sericulture officer. | ⚠️ ಸಾಧ್ಯವಿರುವ ರೋಗನಿರ್ಣಯ, ದೃಢಪಟ್ಟಿಲ್ಲ. ನಿಮ್ಮ ರೇಷ್ಮೆ ಅಧಿಕಾರಿಯನ್ನು ಸಂಪರ್ಕಿಸಿ. | ⚠️ संभावित निदान, पुष्टि नहीं हुई। अपने रेशम अधिकारी से परामर्श करें। |
| 2 | retake_label | 📷 Please retake photo | 📷 ದಯವಿಟ್ಟು ಫೋಟೋ ಮತ್ತೆ ತೆಗೆಯಿರಿ | 📷 कृपया फ़ोटो फिर से लें |
| 2 | refine_btn | 🔍 Update Diagnosis with Symptoms | 🔍 ಲಕ್ಷಣಗಳೊಂದಿಗೆ ರೋಗನಿರ್ಣಯ ನವೀಕರಿಸಿ | 🔍 लक्षणों के साथ निदान अपडेट करें |

## Phase 3 — Retake + not_silkworm states

| Phase | Key | EN | KN | HI |
|---|---|---|---|---|
| 3 | retake_btn | 📷 Retake | 📷 ಮರುಚಿತ್ರೀಕರಿಸಿ | 📷 दोबारा लें |
| 3 | not_silkworm_title | 🔍 Not a Silkworm | 🔍 ರೇಷ್ಮೆ ಹುಳು ಅಲ್ಲ | 🔍 रेशमकीट नहीं है |
| 3 | choose_another_photo | 🖼️ Choose another photo | 🖼️ ಮತ್ತೊಂದು ಫೋಟೋ ಆಯ್ಕೆಮಾಡಿ | 🖼️ दूसरी फ़ोटो चुनें |
| 3 | tips_label | 💡 Helpful Tips: | 💡 ಸಹಾಯಕ ಸಲಹೆಗಳು: | 💡 उपयोगी सुझाव: |
| 3 | conf_retake_msg | Confidence is low. Please retake the photo for an accurate diagnosis. | ವಿಶ್ವಾಸಾರ್ಹತೆ ಕಡಿಮೆಯಾಗಿದೆ. ನಿಖರ ರೋಗನಿರ್ಣಯಕ್ಕಾಗಿ ದಯವಿಟ್ಟು ಫೋಟೋ ಮತ್ತೆ ತೆಗೆಯಿರಿ. | विश्वसनीयता कम है। सटीक निदान के लिए कृपया फ़ोटो फिर से लें। |


