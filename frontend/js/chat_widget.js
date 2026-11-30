/**
 * chat_widget.js – Offline Seric AI Assistant Floating Chat Widget
 * Works offline without external APIs. Included across all app pages.
 */
(function() {
    const CHAT_LABELS = {
        title: { en: "Seric AI Assistant (Offline)", kn: "ಸೆರಿಕ್ ಎಐ ಸಹಾಯಕ (ಆಫ್‌ಲೈನ್)", hi: "सेरिक एआई सहायक (ऑफलाइन)" },
        placeholder: { en: "Ask about diseases, feeding, market...", kn: "ರೋಗ, ಆಹಾರ, ಮಾರುಕಟ್ಟೆ ಬಗ್ಗೆ ಕೇಳಿ...", hi: "रोग, भोजन, मंडी के बारे में पूछें..." },
        send: { en: "Send", kn: "ಕಳುಹಿಸಿ", hi: "भेजें" },
        welcome: {
            en: "👋 Hello! I am your offline sericulture assistant. Ask me anything about silkworm rearing, disease care, or market prices.",
            kn: "👋 ನಮಸ್ಕಾರ! ನಾನು ನಿಮ್ಮ ಆಫ್‌ಲೈನ್ ರೇಷ್ಮೆ ಕೃಷಿ ಸಹಾಯಕ. ರೋಗ ನಿರ್ವಹಣೆ, ಆಹಾರ ಅಥವಾ ಮಾರುಕಟ್ಟೆ ಬಗ್ಗೆ ಏನನ್ನಾದರೂ ಕೇಳಿ.",
            hi: "👋 नमस्ते! मैं आपका ऑफलाइन रेशम सहायक हूँ। रेशमकीट पालन, रोग या मंडी भाव के बारे में कुछ भी पूछें।"
        },
        confidence: { en: "Confidence", kn: "ವಿಶ್ವಾಸಾರ್ಹತೆ", hi: "विश्वसनीयता" }
    };

    function getWidgetLang() {
        return (typeof getLang === 'function') ? getLang() : (localStorage.getItem('lang') || 'en');
    }

    function createWidget() {
        if (document.getElementById('seric-chat-widget-root')) return;

        const lang = getWidgetLang();

        // Inject Styles
        const style = document.createElement('style');
        style.textContent = `
            #seric-chat-btn {
                position: fixed;
                bottom: 25px;
                right: 25px;
                width: 60px;
                height: 60px;
                border-radius: 50%;
                background: linear-gradient(135deg, #1a4a0f, #2d7a1f);
                color: white;
                border: none;
                box-shadow: 0 4px 15px rgba(0,0,0,0.25);
                cursor: pointer;
                font-size: 28px;
                display: flex;
                align-items: center;
                justify-content: center;
                z-index: 9999;
                transition: transform 0.2s, background 0.3s;
            }
            #seric-chat-btn:hover {
                transform: scale(1.08);
            }
            #seric-chat-panel {
                position: fixed;
                bottom: 95px;
                right: 25px;
                width: 360px;
                max-width: calc(100vw - 40px);
                height: 520px;
                max-height: calc(100vh - 120px);
                background: #ffffff;
                border-radius: 16px;
                box-shadow: 0 10px 30px rgba(0,0,0,0.25);
                display: none;
                flex-direction: column;
                overflow: hidden;
                z-index: 9999;
                font-family: inherit;
                border: 1px solid #e0e0e0;
            }
            .chat-header {
                background: linear-gradient(135deg, #1a4a0f, #2d7a1f);
                color: white;
                padding: 14px 18px;
                display: flex;
                align-items: center;
                justify-content: space-between;
                font-weight: 600;
                font-size: 15px;
            }
            .chat-header button {
                background: transparent;
                border: none;
                color: white;
                font-size: 20px;
                cursor: pointer;
            }
            .chat-messages {
                flex: 1;
                padding: 15px;
                overflow-y: auto;
                background: #f9fbf9;
                display: flex;
                flex-direction: column;
                gap: 12px;
            }
            .chat-msg {
                max-width: 85%;
                padding: 10px 14px;
                border-radius: 14px;
                font-size: 13.5px;
                line-height: 1.5;
                word-wrap: break-word;
            }
            .chat-msg.bot {
                background: #ffffff;
                color: #222;
                border: 1px solid #e2e8e0;
                align-self: flex-start;
                border-bottom-left-radius: 4px;
            }
            .chat-msg.user {
                background: #2d7a1f;
                color: #ffffff;
                align-self: flex-end;
                border-bottom-right-radius: 4px;
            }
            .chat-chips {
                padding: 8px 12px;
                background: #f1f6f0;
                border-top: 1px solid #e5ebe4;
                display: flex;
                gap: 6px;
                overflow-x: auto;
                white-space: nowrap;
            }
            .chat-chip {
                background: white;
                border: 1px solid #2d7a1f;
                color: #1a4a0f;
                padding: 4px 10px;
                border-radius: 12px;
                font-size: 12px;
                cursor: pointer;
                transition: background 0.2s;
            }
            .chat-chip:hover {
                background: #e8f3e6;
            }
            .chat-input-bar {
                padding: 10px;
                background: white;
                border-top: 1px solid #e0e0e0;
                display: flex;
                gap: 8px;
            }
            .chat-input-bar input {
                flex: 1;
                padding: 10px 14px;
                border: 1px solid #ccc;
                border-radius: 20px;
                font-size: 13.5px;
                outline: none;
            }
            .chat-input-bar input:focus {
                border-color: #2d7a1f;
            }
            .chat-input-bar button {
                background: #2d7a1f;
                color: white;
                border: none;
                padding: 0 16px;
                border-radius: 20px;
                font-size: 13.5px;
                cursor: pointer;
                font-weight: 600;
            }
        `;
        document.head.appendChild(style);

        // Inject HTML
        const root = document.createElement('div');
        root.id = 'seric-chat-widget-root';
        root.innerHTML = `
            <button id="seric-chat-btn" title="Seric AI Assistant">💬</button>
            <div id="seric-chat-panel">
                <div class="chat-header">
                    <span id="seric-chat-title">${CHAT_LABELS.title[lang] || CHAT_LABELS.title.en}</span>
                    <button id="seric-chat-close">✕</button>
                </div>
                <div class="chat-messages" id="seric-chat-msgs">
                    <div class="chat-msg bot">${CHAT_LABELS.welcome[lang] || CHAT_LABELS.welcome.en}</div>
                </div>
                <div class="chat-chips" id="seric-chat-chips"></div>
                <div class="chat-input-bar">
                    <input type="text" id="seric-chat-input" placeholder="${CHAT_LABELS.placeholder[lang] || CHAT_LABELS.placeholder.en}" />
                    <button id="seric-chat-send">${CHAT_LABELS.send[lang] || CHAT_LABELS.send.en}</button>
                </div>
            </div>
        `;
        document.body.appendChild(root);

        // Bind Events
        const btn = document.getElementById('seric-chat-btn');
        const panel = document.getElementById('seric-chat-panel');
        const closeBtn = document.getElementById('seric-chat-close');
        const sendBtn = document.getElementById('seric-chat-send');
        const input = document.getElementById('seric-chat-input');

        btn.addEventListener('click', () => {
            const isOpen = panel.style.display === 'flex';
            panel.style.display = isOpen ? 'none' : 'flex';
            if (!isOpen) {
                loadSuggestions();
                input.focus();
            }
        });

        closeBtn.addEventListener('click', () => {
            panel.style.display = 'none';
        });

        sendBtn.addEventListener('click', sendQuestion);
        input.addEventListener('keydown', (e) => {
            if (e.key === 'Enter') sendQuestion();
        });
    }

    async function loadSuggestions() {
        const lang = getWidgetLang();
        const chipsContainer = document.getElementById('seric-chat-chips');
        if (!chipsContainer) return;
        try {
            const base = (typeof API_URL !== 'undefined') ? API_URL : 'http://127.0.0.1:8000/api';
            const res = await fetch(`${base}/chat/suggestions/?lang=${lang}`);
            if (res.ok) {
                const data = await res.json();
                renderChips(data.suggestions || []);
            }
        } catch (e) {
            chipsContainer.innerHTML = '';
        }
    }

    function renderChips(chips) {
        const chipsContainer = document.getElementById('seric-chat-chips');
        if (!chipsContainer) return;
        chipsContainer.innerHTML = chips.map(q => `<div class="chat-chip" title="${q}">${q}</div>`).join('');
        chipsContainer.querySelectorAll('.chat-chip').forEach(el => {
            el.addEventListener('click', () => {
                const input = document.getElementById('seric-chat-input');
                if (input) {
                    input.value = el.textContent;
                    sendQuestion();
                }
            });
        });
    }

    async function sendQuestion() {
        const input = document.getElementById('seric-chat-input');
        const q = input.value.trim();
        if (!q) return;

        const msgs = document.getElementById('seric-chat-msgs');
        const lang = getWidgetLang();

        // User bubble
        const userDiv = document.createElement('div');
        userDiv.className = 'chat-msg user';
        userDiv.textContent = q;
        msgs.appendChild(userDiv);
        input.value = '';
        msgs.scrollTop = msgs.scrollHeight;

        // Bot loading bubble
        const botDiv = document.createElement('div');
        botDiv.className = 'chat-msg bot';
        botDiv.textContent = '...';
        msgs.appendChild(botDiv);
        msgs.scrollTop = msgs.scrollHeight;

        try {
            const base = (typeof API_URL !== 'undefined') ? API_URL : 'http://127.0.0.1:8000/api';
            const res = await fetch(`${base}/chat/`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ q: q, lang: lang })
            });

            if (res.ok) {
                const data = await res.json();
                botDiv.innerHTML = `${data.answer} <div style="font-size:11px;color:#777;margin-top:6px;">(${CHAT_LABELS.confidence[lang] || 'Confidence'}: ${Math.round(data.confidence * 100)}% | ${data.source || 'Offline Guide'})</div>`;
                if (data.suggestions && data.suggestions.length) {
                    renderChips(data.suggestions);
                }
            } else {
                botDiv.textContent = 'Error connecting to chatbot service.';
            }
        } catch (e) {
            botDiv.textContent = 'Offline Assistant unavailable. Please check your connection.';
        }
        msgs.scrollTop = msgs.scrollHeight;
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', createWidget);
    } else {
        createWidget();
    }
})();
