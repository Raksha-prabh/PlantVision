import { useState, useEffect, useRef } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "./auth-context";

const API_URL = "http://127.0.0.1:8000";

const UI = {
  en: {
    title: "Chatbot Assistant",
    subtitle: "Ask about jasmine farming in your own language.",
    language: "Language",
    placeholder: "Type your question...",
    send: "Send",
    sending: "Sending...",
    clear: "Clear chat",
    intro:
      "Namaste! I can help with jasmine diseases, fertilizer, watering, harvesting, " +
      "pests, pruning and yield. Tap a question below, type your own, or use the " +
      "microphone to speak.",
    fallback: "Sorry, something went wrong. Please try again.",
    notLoggedIn: "You need to log in to use the chatbot.",
    replyTo: "Go to page",
    you: "You",
    assistant: "Assistant",
    askByVoice: "Speak",
    listening: "Listening...",
    stopListening: "Stop",
    readAloud: "Read aloud",
    autoSpeakOn: "Voice replies on",
    autoSpeakOff: "Voice replies off",
    stopSpeaking: "Stop voice",
    micDenied:
      "Microphone permission was denied. Allow it in your browser settings, then tap the microphone again.",
    noSpeech: "I could not hear anything. Please speak again.",
    noMic: "No microphone was found on this device.",
    voiceNetwork:
      "Speech recognition needs an internet connection. Please type your question instead.",
    voiceError: "Speech recognition failed. Please try again.",
    voiceUnsupported: "Voice input is not available in this browser.",
    speechUnavailable: "Voice is unavailable right now. Please read the text reply.",
    confidenceLabel: "Confidence",
    lowConfidence:
      "I am not fully sure about this answer. Please confirm with a local " +
      "agriculture officer or by uploading a leaf photo on the Disease Detection page.",
    moreInfo: "For more queries, visit",
    moreInfoName: "TNAU Agritech – Jasmine Cultivation",
  },
  kn: {
    title: "ಚಾಟ್‌ಬಾಟ್ ಸಹಾಯಕ",
    subtitle: "ನಿಮ್ಮ ಭಾಷೆಯಲ್ಲೇ ಮಲ್ಲಿಗೆ ಬೆಳೆಗಳ ಬಗ್ಗೆ ಕೇಳಿ.",
    language: "ಭಾಷೆ",
    placeholder: "ನಿಮ್ಮ ಪ್ರಶ್ನೆ ಬರೆಯಿರಿ...",
    send: "ಕಳುಹಿಸಿ",
    sending: "ಕಳುಹಿಸಲಾಗುತ್ತಿದೆ...",
    clear: "ಚಾಟ್ ಅಳಿಸಿ",
    intro:
      "ನಮಸ್ಕಾರ! ಮಲ್ಲಿಗೆ ರೋಗಗಳು, ಗೊಬ್ಬರ, ನೀರು, ಕೊಯ್ಲು, ಕೀಟಗಳು, ಕೊಳೆಯುವಿಕೆ " +
      "ಮತ್ತು ಇಳುವರಿ ಬಗ್ಗೆ ಸಹಾಯ ಮಾಡುತ್ತೇನೆ. ಕೆಳಗಿನ ಪ್ರಶ್ನೆ ಆರಿಸಿ, ಬರೆಯಿರಿ " +
      "ಅಥವಾ ಮೈಕ್ರೊಫೋನ್ ಬಳಸಿ ಮಾತಿನಲ್ಲಿ ಕೇಳಿ.",
    fallback: "ಕ್ಷಮಿಸಿ, ಏನೋ ತಪ್ಪಾಗಿದೆ. ದಯವಿಟ್ಟು ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.",
    notLoggedIn: "ಚಾಟ್‌ಬಾಟ್ ಬಳಸಲು ಲಾಗಿನ್  ಆಗಬೇಕು.",
    replyTo: "ಪುಟಕ್ಕೆ ಹೋಗಿ",
    you: "ನೀವು",
    assistant: "ಸಹಾಯಕ",
    askByVoice: "ಮಾತಿನಲ್ಲಿ ಕೇಳಿ",
    listening: "ಕೇಳುತ್ತಿದೆ...",
    stopListening: "ನಿಲ್ಲಿಸಿ",
    readAloud: "ಓದಿ ಕೇಳಿಸಿ",
    autoSpeakOn: "ಧ್ವನಿ ಉತ್ತರ ಆನ್",
    autoSpeakOff: "ಧ್ವನಿ ಉತ್ತರ ಆಫ್",
    stopSpeaking: "ಧ್ವನಿ ನಿಲ್ಲಿಸಿ",
    micDenied:
      "ಮೈಕ್ರೊಫೋನ್ ಅನುಮತಿ ನಿರಾಕರಿಸಲಾಗಿದೆ. ಬ್ರೌಸರ್ ಸೆಟ್ಟಿಂಗ್‌ಗಳಲ್ಲಿ ಅನುಮತಿ " +
      "ನೀಡಿ, ನಂತರ ಮತ್ತೆ ಮೈಕ್ರೊಫೋನ್ ಒತ್ತಿ.",
    noSpeech: "ಯಾವುದೇ ಧ್ವನಿ ಕೇಳಿಸಲ್ಪಟ್ಟಿಲ್ಲ. ದಯವಿಟ್ಟು ಮತ್ತೆ ಮಾತಿನಲ್ಲಿ ಹೇಳಿ.",
    noMic: "ಈ ಸಾಧನದಲ್ಲಿ ಮೈಕ್ರೊಫೋನ್ ಸಿಗಲಿಲ್ಲ.",
    voiceNetwork:
      "ಶಬ್ದ ಗುರುತಿಸುವುದಕ್ಕೆ ಇಂಟರ್ನೆಟ್ ಅಗತ್ಯ. ದಯವಿಟ್ಟು ಪ್ರಶ್ನೆ ಬರೆಯಿರಿ.",
    voiceError: "ಶಬ್ದ ಗುರುತಿಸುವಿಕೆ ವಿಫಲವಾಗಿದೆ. ದಯವಿಟ್ಟು ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.",
    voiceUnsupported: "ಈ ಬ್ರೌಸರ್‌ನಲ್ಲಿ ಮಾತಿನ ಆಮಗೆ ಲಭ್ಯವಿಲ್ಲ.",
    speechUnavailable: "ಧ್ವನಿ ಈಗ ಲಭ್ಯವಿಲ್ಲ. ದಯವಿಟ್ಟು ಉತ್ತರವನ್ನು ಓದಿ.",
    confidenceLabel: "ವಿಶ್ವಾಸ",
    lowConfidence:
      "ಈ ಉತ್ತರದ ಬಗ್ಗೆ ನನಗೆ ಪೂರ್ಣ ಖಚಿತತೆ ಇಲ್ಲ. ದಯವಿಟ್ಟು ಸ್ಥಳೀಯ ಕೃಷಿ ಅಧಿಕಾರಿಯನ್ನು " +
      "ಸಂಪರ್ಕಿಸಿ ಅಥವಾ ರೋಗ ಪತ್ತೆ ಪುಟದಲ್ಲಿ ಎಲೆಯ ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ ದೃಢಪಡಿಸಿ.",
    moreInfo: "ಹೆಚ್ಚಿನ ಮಾಹಿತಿಗಾಗಿ, ಭೇಟಿ ನೀಡಿ",
    moreInfoName: "TNAU ಅಗ್ರಿಟೆಕ್ – ಮಲ್ಲಿಗೆ ಬೆಳೆ ಮಾಹಿತಿ",
  },
  hi: {
    title: "चैटबॉट सहायक",
    subtitle: "अपनी ही भाषा में जैस्मिन की खेती के बारे में पूछिए।",
    language: "भाषा",
    placeholder: "अपना प्रश्न लिखिए...",
    send: "भेजें",
    sending: "भेजा जा रहा है...",
    clear: "चैट साफ़ करें",
    intro:
      "नमस्ते! मैं जैस्मिन के रोग, खाद, सिंचाई, तुड़ाई, कीट, छँटाई और उपज के " +
      "बारे में मदद कर सकता हूं। नीचे दिया गया प्रश्न चुनें, प्रश्न लिखें, " +
      "या माइक्रोफ़ोन से बोलकर पूछें।",
    fallback: "क्षमा करें, कुछ गड़बड़ हो गई। कृपया फिर कोशिश करें.",
    notLoggedIn: "चैटबॉट का उपयोग करने के लिए लॉगिन करना होगा।",
    replyTo: "पेज पर जाएँ",
    you: "आप",
    assistant: "सहायक",
    askByVoice: "बोलकर पूछें",
    listening: "सुन रहा हूं...",
    stopListening: "रोकें",
    readAloud: "सुनाएं",
    autoSpeakOn: "ध्वनि उत्तर चालू",
    autoSpeakOff: "ध्वनि उत्तर बंद",
    stopSpeaking: "ध्वनि रोकें",
    micDenied:
      "माइक्रोफ़ोन की अनुमति नहीं मिली। ब्राउज़र सेटिंग्स में अनुमति दें, फिर " +
      "माइक्रोफ़ोन फिर से दबाएं।",
    noSpeech: "मैं कुछ सुन नहीं पाया। कृपया फिर से बोलिए।",
    noMic: "इस डिवाइस में माइक्रोफ़ोन नहीं मिला।",
    voiceNetwork:
      "आवाज़ पहचानने के लिए इंटरनेट चाहिए। कृपया अपना प्रश्न लिखिए।",
    voiceError: "आवाज़ पहचानना विफल रहा। कृपया फिर कोशिश करें।",
    voiceUnsupported: "इस ब्राउज़र में आवाज़ उपलब्ध नहीं है।",
    speechUnavailable: "ध्वनि अभी उपलब्ध नहीं है। कृपया उत्तर पढ़िए।",
    confidenceLabel: "विश्वास",
    lowConfidence:
      "मुझे इस उत्तर पर पूरा भरोसा नहीं है। कृपया किसी स्थानीय कृषि अधिकारी से " +
      "पुष्टि करें या रोग पहचान पेज पर पत्ती की फोटो अपलोड करके जांचें।",
    moreInfo: "अधिक जानकारी के लिए, देखें",
    moreInfoName: "TNAU एग्रीटेक – चमेली खेती मार्गदर्शन",
  },
};

const LANGUAGE_LABELS = { en: "English", kn: "ಕನ್ನಡ", hi: "हिन्दी" };

// BCP-47 tags used for both speech recognition and speech synthesis.
const SPEECH_LANGS = { en: "en-IN", kn: "kn-IN", hi: "hi-IN" };

const PAGE_LABELS = {
  "/": { en: "Disease Detection", kn: "ರೋಗ ಪತ್ತ", hi: "रोग पहचान" },
  "/weather-soil": { en: "Weather & Soil", kn: "ಹವಾಮಾನ ಮತ್ತು ಮಣ್ಣು", hi: "मौसम और मिट्टी" },
  "/yield": { en: "Yield Prediction", kn: "ಇಳುವರಿ ನಿರ್ಣಯ", hi: "उपज अनुमान" },
};

const MORE_INFO_URL = "https://agritech.tnau.ac.in/horticulture/horti_flower%20crops_malligai.html";

const SpeechRecognitionCtor =
  typeof window !== "undefined"
    ? window.SpeechRecognition || window.webkitSpeechRecognition
    : null;

const recognitionSupported = Boolean(SpeechRecognitionCtor);
const synthesisSupported =
  typeof window !== "undefined" && "speechSynthesis" in window;

// Stops whatever is currently making noise and frees the object URL. Kept
// outside the component and free of setState so it is safe to call from an
// effect without triggering a cascading render.
function haltPlayback(audioRef, audioUrlRef) {
  if (audioRef.current) {
    audioRef.current.pause();
    audioRef.current.currentTime = 0;
    audioRef.current.onended = null;
    audioRef.current.onerror = null;
    audioRef.current = null;
  }
  if (audioUrlRef.current) {
    URL.revokeObjectURL(audioUrlRef.current);
    audioUrlRef.current = null;
  }
  window.speechSynthesis?.cancel();
}

export default function Chatbot() {
  const { token, user } = useAuth();
  const [language, setLanguage] = useState(user?.preferred_language || "en");
  const [messages, setMessages] = useState([]);
  const [suggestions, setSuggestions] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [listening, setListening] = useState(false);
  const [interim, setInterim] = useState("");
  const [voiceError, setVoiceError] = useState("");
  const [autoSpeak, setAutoSpeak] = useState(true);
  const [speakingIndex, setSpeakingIndex] = useState(null);
  const bottomRef = useRef(null);
  const recognitionRef = useRef(null);
  const audioRef = useRef(null);
  const audioUrlRef = useRef(null);
  const playIdRef = useRef(0);

  const t = UI[language] || UI.en;

  useEffect(() => {
    if (!token) return;

    async function loadStarter() {
      try {
        const res = await fetch(`${API_URL}/api/chat/starter-questions?language=${language}`, {
          headers: { Authorization: `Bearer ${token}` },
        });
        if (res.ok) {
          const data = await res.json();
          setSuggestions(data.questions.slice(0, 6));
        }
      } catch {
        // Starter questions are a convenience, the chat still works without them.
      }
    }
    loadStarter();
  }, [token, language]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading, interim]);

  useEffect(() => {
    return () => {
      recognitionRef.current?.abort();
      recognitionRef.current = null;
      playIdRef.current += 1;
      haltPlayback(audioRef, audioUrlRef);
    };
  }, []);

  // A reply that is already being read in the previous language must not keep
  // playing after the farmer switches language.
  useEffect(() => {
    playIdRef.current += 1;
    haltPlayback(audioRef, audioUrlRef);
  }, [language]);

  function stopSpeaking() {
    playIdRef.current += 1;
    haltPlayback(audioRef, audioUrlRef);
    setSpeakingIndex(null);
  }

  // Browser fallback. English and Hindi can be read aloud on Windows, Kannada
  // cannot, so this only runs when the server voice could not be reached.
  function speakLocally(text, index, playId) {
    if (!synthesisSupported) {
      setSpeakingIndex(null);
      setVoiceError(t.speechUnavailable);
      return;
    }
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = SPEECH_LANGS[language] || "en-IN";
    utterance.rate = 0.95;
    utterance.pitch = 1;
    utterance.onstart = () => {
      if (playIdRef.current === playId) setSpeakingIndex(index);
    };
    utterance.onend = () => {
      if (playIdRef.current === playId) setSpeakingIndex(null);
    };
    utterance.onerror = () => {
      if (playIdRef.current === playId) setSpeakingIndex(null);
    };
    window.speechSynthesis.speak(utterance);
  }

  async function speak(text, index) {
    if (!text) return;
    stopSpeaking();
    setVoiceError("");

    const playId = playIdRef.current;

    try {
      const res = await fetch(`${API_URL}/api/chat/speak`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ text, language }),
      });
      if (!res.ok) throw new Error("speak failed");

      const blob = await res.blob();
      if (playIdRef.current !== playId) return;

      const url = URL.createObjectURL(blob);
      const audio = new Audio(url);
      audioRef.current = audio;
      audioUrlRef.current = url;

      audio.onplay = () => {
        if (playIdRef.current === playId) setSpeakingIndex(index);
      };
      audio.onended = () => {
        if (playIdRef.current === playId) stopSpeaking();
      };
      audio.onerror = () => {
        if (playIdRef.current !== playId) return;
        speakLocally(text, index, playId);
      };

      await audio.play();
      return;
    } catch {
      if (playIdRef.current !== playId) return;
    }

    speakLocally(text, index, playId);
  }

  function startListening() {
    if (!recognitionSupported || listening || loading) return;

    // Never record the synthesised reply, it would be transcribed back to us.
    stopSpeaking();
    setVoiceError("");

    const recognition = new SpeechRecognitionCtor();
    recognition.lang = SPEECH_LANGS[language] || "en-IN";
    recognition.continuous = false;
    recognition.interimResults = true;
    recognition.maxAlternatives = 1;

    recognition.onresult = (event) => {
      let finalText = "";
      let interimText = "";
      for (let i = event.resultIndex; i < event.results.length; i++) {
        const result = event.results[i];
        const transcript = result[0]?.transcript || "";
        if (result.isFinal) finalText += transcript;
        else interimText += transcript;
      }

      if (interimText) {
        setInterim(interimText);
        setInput(interimText);
      }

      if (finalText.trim()) {
        const question = finalText.trim();
        setInterim("");
        setInput("");
        recognitionRef.current = null;
        sendMessage(question);
      }
    };

    recognition.onerror = (event) => {
      recognitionRef.current = null;
      setListening(false);
      setInterim("");
      if (event.error === "not-allowed" || event.error === "service-not-allowed") {
        setVoiceError(t.micDenied);
      } else if (event.error === "no-speech") {
        setVoiceError(t.noSpeech);
      } else if (event.error === "audio-capture") {
        setVoiceError(t.noMic);
      } else if (event.error === "network") {
        setVoiceError(t.voiceNetwork);
      } else if (event.error !== "aborted") {
        setVoiceError(t.voiceError);
      }
    };

    recognition.onend = () => {
      recognitionRef.current = null;
      setListening(false);
      setInterim("");
    };

    recognitionRef.current = recognition;
    setListening(true);

    try {
      recognition.start();
    } catch {
      // start() throws if this recogniser is already running.
      recognitionRef.current = null;
      setListening(false);
    }
  }

  function stopListening() {
    recognitionRef.current?.stop();
  }

  async function sendMessage(text) {
    const question = (text ?? input).trim();
    if (!question || loading) return;

    setInput("");
    setError("");
    setVoiceError("");
    setLoading(true);
    setSuggestions([]);
    setMessages((prev) => [...prev, { role: "user", content: question }]);

    try {
      const res = await fetch(`${API_URL}/api/chat`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ message: question, language }),
      });

      if (res.status === 401) {
        setError(t.notLoggedIn);
        return;
      }

      if (!res.ok) {
        const detail = await res.json().catch(() => ({}));
        const message =
          typeof detail.detail === "string" ? detail.detail : t.fallback;
        throw new Error(message);
      }

      const data = await res.json();
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: data.reply,
          intent: data.intent,
          confidence: data.confidence,
          lowConfidence: !!data.low_confidence,
          suggestedPage: data.suggested_page,
        },
      ]);
      setSuggestions(data.suggested_questions || []);
      if (autoSpeak) speak(data.reply, messages.length);
    } catch (err) {
      setError(err.message || t.fallback);
    } finally {
      setLoading(false);
    }
  }

  async function clearChat() {
    recognitionRef.current?.abort();
    stopSpeaking();
    setMessages([]);
    setError("");
    setVoiceError("");
    try {
      await fetch(`${API_URL}/api/chat/history`, {
        method: "DELETE",
        headers: { Authorization: `Bearer ${token}` },
      });
    } catch {
      // Clearing the screen is the visible part that matters.
    }
    const res = await fetch(
      `${API_URL}/api/chat/starter-questions?language=${language}`,
      { headers: { Authorization: `Bearer ${token}` } }
    ).catch(() => null);
    if (res && res.ok) {
      const data = await res.json();
      setSuggestions(data.questions.slice(0, 6));
    }
  }

  return (
    <div style={styles.page}>
      <div style={styles.header}>
        <div>
          <h1 style={styles.title}>{t.title}</h1>
          <p style={styles.subtitle}>{t.subtitle}</p>
        </div>
        <div style={styles.headerRight}>
          <button
            onClick={() => {
                if (speakingIndex !== null) {
                  stopSpeaking();
                } else {
                  setAutoSpeak((prev) => !prev);
                }
              }}
            style={{
              ...styles.voiceToggle,
              color: autoSpeak && speakingIndex === null ? "#2E8B3D" : "#777",
              borderColor: autoSpeak ? "#cfe3d2" : "#ddd",
              background: autoSpeak ? "#f1f8f2" : "#fff",
            }}
            title={autoSpeak ? t.autoSpeakOn : t.autoSpeakOff}
          >
            {autoSpeak ? "🔊" : "🔇"} {autoSpeak ? t.autoSpeakOn : t.autoSpeakOff}
          </button>
          <select
            value={language}
            onChange={(e) => {
              stopSpeaking();
              setSpeakingIndex(null);
              setLanguage(e.target.value);
            }}
            style={styles.languageSelect}
            aria-label={t.language}
          >
            {Object.entries(LANGUAGE_LABELS).map(([code, label]) => (
              <option key={code} value={code}>
                {label}
              </option>
            ))}
          </select>
          {messages.length > 0 && (
            <button onClick={clearChat} style={styles.clearButton}>
              {t.clear}
            </button>
          )}
        </div>
      </div>

      <div style={styles.chatBox}>
        {messages.length === 0 ? (
          <p style={styles.intro}>{t.intro}</p>
        ) : (
          messages.map((m, i) => (
            <div
              key={i}
              style={{
                ...styles.bubble,
                alignSelf: m.role === "user" ? "flex-end" : "flex-start",
                background: m.role === "user" ? "#2E8B3D" : "#fff",
                color: m.role === "user" ? "#fff" : "#1a1a1a",
                borderColor: m.role === "user" ? "#2E8B3D" : "#ddd",
              }}
            >
              <span style={styles.bubbleRole}>
                {m.role === "user" ? t.you : t.assistant}
              </span>
              <span>{m.content}</span>
              {m.role === "assistant" &&
                typeof m.confidence === "number" &&
                !["greeting", "history", "unknown"].includes(m.intent) && (
                  <span
                    style={{
                      ...styles.confidence,
                      color: m.lowConfidence ? "#B26A00" : "#2E8B3D",
                    }}
                  >
                    {t.confidenceLabel}: {Math.round(m.confidence * 100)}%
                  </span>
                )}
              {m.role === "assistant" && m.lowConfidence && (
                <span style={styles.lowConfidence}>{t.lowConfidence}</span>
              )}
              {m.role === "assistant" && (
                <button
                  onClick={() =>
                    speakingIndex === i ? stopSpeaking() : speak(m.content, i)
                  }
                  style={styles.speakButton}
                  title={t.readAloud}
                  aria-label={t.readAloud}
                >
                  {speakingIndex === i ? "⏹ " + t.stopSpeaking : "🔊 " + t.readAloud}
                </button>
              )}
              {m.suggestedPage && PAGE_LABELS[m.suggestedPage] && (
                <Link
                  to={m.suggestedPage}
                  style={styles.pageLink}
                >
                  {t.replyTo}: {PAGE_LABELS[m.suggestedPage][language]}
                </Link>
              )}
            </div>
          ))
        )}

        {loading && (
          <div style={{ ...styles.bubble, alignSelf: "flex-start", background: "#fff" }}>
            {t.sending}
          </div>
        )}

        {error && <p style={styles.error}>{error}</p>}

        {suggestions.length > 0 && !loading && (
          <div style={styles.chips}>
            {suggestions.map((s, i) => (
              <button
                key={i}
                onClick={() => sendMessage(s)}
                style={styles.chip}
              >
                {s}
              </button>
            ))}
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      <div style={styles.moreInfoBar}>
        <span>{t.moreInfo} </span>
        <a href={MORE_INFO_URL} style={styles.moreInfoLink}>
          {t.moreInfoName}
        </a>
      </div>

      {recognitionSupported && (
        <div style={styles.voiceStatus} role="status" aria-live="polite">
          {listening ? (
            <>
              <span className="jv-pulse" style={styles.recordDot} />
              <span>{t.listening}</span>
            </>
          ) : (
            voiceError && <span style={styles.voiceErrorText}>{voiceError}</span>
          )}
        </div>
      )}
      {!recognitionSupported && (
        <div style={styles.voiceStatus}>
          <span style={styles.voiceErrorText}>{t.voiceUnsupported}</span>
        </div>
      )}

      <form
        onSubmit={(e) => {
          e.preventDefault();
          sendMessage();
        }}
        style={styles.composer}
      >
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder={listening ? t.listening : t.placeholder}
          style={styles.input}
        />
        {recognitionSupported && (
          <button
            type="button"
            onClick={listening ? stopListening : startListening}
            disabled={loading}
            className={listening ? "jv-pulse" : undefined}
            style={{
              ...styles.micButton,
              background: listening ? "#C0392B" : "#f1f8f2",
              color: listening ? "#fff" : "#2E8B3D",
              borderColor: listening ? "#C0392B" : "#cfe3d2",
              opacity: loading ? 0.5 : 1,
            }}
            title={listening ? t.stopListening : t.askByVoice}
            aria-label={listening ? t.stopListening : t.askByVoice}
          >
            {listening ? "⏹" : "🎤"}
          </button>
        )}
        <button type="submit" disabled={loading || !input.trim()} style={styles.sendButton}>
          {loading ? t.sending : t.send}
        </button>
      </form>
    </div>
  );
}

const styles = {
  page: {
    maxWidth: 760,
    margin: "0 auto",
    padding: "24px 20px",
    fontFamily: "'Plus Jakarta Sans', system-ui, -apple-system, sans-serif",
    color: "#1a1a1a",
    display: "flex",
    flexDirection: "column",
    height: "calc(100vh - 57px)",
  },
  header: {
    display: "flex",
    alignItems: "flex-start",
    justifyContent: "space-between",
    gap: 12,
    flexWrap: "wrap",
  },
  headerRight: { display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" },
  title: { fontSize: 26, margin: 0 },
  subtitle: { color: "#555", margin: "4px 0 0", fontSize: 14 },
  languageSelect: {
    padding: "8px 10px",
    fontSize: 14,
    border: "1px solid #ccc",
    borderRadius: 6,
    background: "#fff",
    color: "#1a1a1a",
    colorScheme: "light",
    cursor: "pointer",
  },
  clearButton: {
    padding: "8px 12px",
    fontSize: 13,
    color: "#c0392b",
    background: "#fff",
    border: "1px solid #f0c9c4",
    borderRadius: 6,
    cursor: "pointer",
  },
  voiceToggle: {
    padding: "8px 12px",
    fontSize: 13,
    border: "1px solid #ddd",
    borderRadius: 6,
    cursor: "pointer",
    whiteSpace: "nowrap",
  },
  chatBox: {
    flex: 1,
    overflowY: "auto",
    display: "flex",
    flexDirection: "column",
    gap: 10,
    padding: "20px 4px",
  },
  intro: {
    color: "#555",
    background: "#fff",
    border: "1px solid #ddd",
    borderRadius: 10,
    padding: 16,
    margin: 0,
    fontSize: 15,
    lineHeight: 1.6,
  },
  bubble: {
    maxWidth: "80%",
    padding: "10px 14px",
    borderRadius: 12,
    border: "1px solid #ddd",
    display: "flex",
    flexDirection: "column",
    gap: 4,
    fontSize: 15,
    lineHeight: 1.6,
    boxShadow: "0 1px 2px rgba(0,0,0,0.04)",
  },
  bubbleRole: { fontSize: 11, fontWeight: 700, opacity: 0.7 },
  confidence: { fontSize: 12, fontWeight: 600, marginTop: 2 },
  lowConfidence: {
    fontSize: 12,
    lineHeight: 1.5,
    color: "#B26A00",
    background: "#fff7e6",
    border: "1px solid #ffe0a3",
    borderRadius: 8,
    padding: "6px 8px",
    marginTop: 4,
  },
  speakButton: {
    alignSelf: "flex-start",
    marginTop: 2,
    padding: "5px 10px",
    fontSize: 12,
    fontWeight: 600,
    color: "#245c2c",
    background: "#f1f8f2",
    border: "1px solid #cfe3d2",
    borderRadius: 14,
    cursor: "pointer",
  },
  pageLink: { fontSize: 13, fontWeight: 600, color: "#2E8B3D" },
  chips: { display: "flex", flexWrap: "wrap", gap: 8, marginTop: 4 },
  chip: {
    padding: "8px 12px",
    fontSize: 13,
    background: "#f1f8f2",
    color: "#245c2c",
    border: "1px solid #cfe3d2",
    borderRadius: 16,
    cursor: "pointer",
    textAlign: "left",
  },
  error: { color: "#c0392b", margin: 0 },
  voiceStatus: {
    display: "flex",
    alignItems: "center",
    gap: 8,
    minHeight: 22,
    padding: "4px 2px 0",
    fontSize: 13,
    color: "#555",
  },
  recordDot: {
    width: 10,
    height: 10,
    borderRadius: "50%",
    background: "#C0392B",
    display: "inline-block",
  },
  voiceErrorText: { color: "#c0392b" },
  moreInfoBar: {
    marginTop: 10,
    fontSize: 12,
    color: "#666",
    textAlign: "center",
  },
  moreInfoLink: {
    color: "#2E8B3D",
    fontWeight: 600,
    textDecoration: "underline",
    textUnderlineOffset: 2,
  },
  composer: { display: "flex", gap: 10, paddingTop: 12 },
  input: {
    flex: 1,
    padding: "12px 14px",
    fontSize: 15,
    border: "1px solid #ccc",
    borderRadius: 8,
    color: "#1a1a1a",
    background: "#fff",
    colorScheme: "light",
    caretColor: "#2E8B3D",
    WebkitTextFillColor: "#1a1a1a",
  },
  micButton: {
    flexShrink: 0,
    width: 46,
    padding: "10px 0",
    borderRadius: 8,
    fontSize: 19,
    border: "1px solid #cfe3d2",
    cursor: "pointer",
  },
  sendButton: {
    flexShrink: 0,
    padding: "12px 22px",
    fontSize: 15,
    fontWeight: 600,
    color: "#fff",
    background: "#2E8B3D",
    border: "none",
    borderRadius: 8,
    cursor: "pointer",
  },
};