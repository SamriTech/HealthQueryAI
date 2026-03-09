import React, { useState } from "react";
import axios from "axios";
import Sidebar from "./components/Sidebar";
import ChatInterface from "./components/ChatInterface";
import AnalysisStage from "./components/AnalysisStage";

export default function App() {
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState([]);
  const [activeData, setActiveData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [sessionId, setSessionId] = useState(
    Math.random().toString(36).substring(7),
  );

  const handleSend = async () => {
    if (!input.trim()) return;

    // 1. Update UI with User Message
    const userMessage = { role: "user", text: input };
    setMessages((prev) => [...prev, userMessage]);
    
    const currentInput = input; 
    setInput("");
    setLoading(true);

    try {
      // 2. Call FastAPI Backend
      const res = await axios.post("http://localhost:8000/api/chat", {
        prompt: currentInput,
        session_id: sessionId,
      });

      // 3. Update UI with Bot Response
      const botMessage = { role: "bot", text: res.data.chat_message };
      setMessages((prev) => [...prev, botMessage]);

      // 4. Send data to the Analysis Stage if records exist
      if (res.data.data && res.data.data.length > 0) {
        setActiveData({
          ...res.data,
          query: currentInput, 
        });
      } else {
        setActiveData(null);
      }
    } catch (err) {
      console.error("API Error:", err.response?.data || err.message);
      setMessages((prev) => [
        ...prev,
        { role: "bot", text: "Connection error. Please ensure the backend is running." },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleVoiceSend = async (audioBlob) => {
    // 1. START THE SPINNER IMMEDIATELY
    setLoading(true);

    try {
      // 2. Prepare the audio for the backend
      const formData = new FormData();
      formData.append("audio", audioBlob, "query.webm");
      formData.append("session_id", sessionId);

      // 3. Send to FastAPI
      const res = await axios.post("http://localhost:8000/api/voice", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });

      // 4. Update Chat with what Whisper heard (transcribed_text)
      if (res.data.transcribed_text) {
        setMessages((prev) => [
          ...prev,
          { role: "user", text: res.data.transcribed_text },
          { role: "bot", text: res.data.chat_message },
        ]);
      }

      // 5. Update the Graph/Analysis Stage
      if (res.data.data && res.data.data.length > 0) {
        setActiveData({
          ...res.data,
          query: res.data.transcribed_text,
        });
      }
    } catch (err) {
      console.error("Voice API Error:", err);
      setMessages((prev) => [
        ...prev,
        { role: "bot", text: "Sorry, I couldn't process that voice command." },
      ]);
    } finally {
      // 6. STOP THE SPINNER
      setLoading(false);
    }
  };


  const resetChat = () => {
    setMessages([]);
    setActiveData(null);
    setSessionId(Math.random().toString(36).substring(7));
  };

  return (
    <div className="h-screen w-full bg-slate-950 text-slate-50 font-sans flex overflow-hidden">
      
      <div className="flex w-full h-full bg-slate-900/80 backdrop-blur">
        
        <Sidebar messages={messages} onReset={resetChat} />
        
        <div className="flex flex-1 flex-col md:flex-row overflow-hidden">
          <ChatInterface
            messages={messages}
            input={input}
            setInput={setInput}
            onSend={handleSend}
            onVoiceSend={handleVoiceSend}
            loading={loading}
          />
          <AnalysisStage activeData={activeData} />
        </div>
      </div>
    </div>
  );
}