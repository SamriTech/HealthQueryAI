import React, { useRef, useEffect, useState } from "react";
import { Send, Bot, User, Loader2, Mic, Square, Plus } from "lucide-react";

export default function ChatInterface({
  messages,
  input,
  setInput,
  onSend,
  onVoiceSend, // New prop for audio handling
  loading,
}) {
  const chatEndRef = useRef(null);
  const [isRecording, setIsRecording] = useState(false);
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  // --- Voice Recording Logic ---
  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      
      // 1. Explicitly set the mimeType so the backend knows the format
      const options = { mimeType: 'audio/webm;codecs=opus' };
      mediaRecorderRef.current = new MediaRecorder(stream, options);
      
      audioChunksRef.current = [];
      
      mediaRecorderRef.current.ondataavailable = (e) => {
        if (e.data.size > 0) {
          audioChunksRef.current.push(e.data);
        }
      };

      mediaRecorderRef.current.onstop = () => {
        // 2. Create the blob with the explicit type
        const audioBlob = new Blob(audioChunksRef.current, { type: "audio/webm" });
        
        // 3. Only send if we actually captured data
        if (typeof onVoiceSend === "function") {
          if (audioBlob.size > 0) {
            onVoiceSend(audioBlob);
          }
        } else {
          console.error("Critical Error: onVoiceSend prop is missing or not a function!");
        }
      };

      // 4. Request data every 1 second to keep the buffer active
      mediaRecorderRef.current.start(1000); 
      setIsRecording(true);
    } catch (err) {
      alert("Microphone access denied or not found.");
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
      mediaRecorderRef.current.stream.getTracks().forEach((track) => track.stop());
    }
  };

  return (
    <section className="flex-1 flex flex-col border-t md:border-t-0 md:border-r border-slate-800 bg-slate-900/60 min-w-[0]">
      {/* Header (Keep your original) */}
      <div className="px-5 py-4 border-b border-slate-800 bg-gradient-to-r from-slate-900/80 to-slate-900/40 backdrop-blur-md sticky top-0 z-10">
        <h2 className="text-xs font-semibold uppercase tracking-[0.25em] text-slate-500">Query assistant</h2>
      </div>

      {/* Messages View */}
      <div className="flex-1 overflow-y-auto px-5 py-6 space-y-4">
        {messages.map((msg, idx) => (
          <div key={idx} className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}>
             <div className={`px-4 py-3 rounded-2xl text-sm ${msg.role === "user" ? "bg-blue-600 text-white" : "bg-slate-800 text-slate-100"}`}>
                {msg.text}
             </div>
          </div>
        ))}
        <div ref={chatEndRef} />
      </div>

      {/* --- INPUT BAR WITH MIC INSIDE --- */}
      <div className="px-5 py-4 bg-slate-950/80 border-t border-slate-800">
        <div className="max-w-3xl mx-auto flex items-center bg-slate-900 border border-slate-700/80 rounded-2xl px-3 focus-within:ring-2 focus-within:ring-blue-500/50 transition-all">
          
          {/* Plus Icon (Optional, keep if you want it) */}
          <button className="p-2 text-slate-500 hover:text-slate-300">
            <Plus size={20} />
          </button>

          {/* Actual Text Input */}
          <input
            type="text"
            className="flex-1 bg-transparent border-none text-sm text-slate-100 placeholder:text-slate-500 focus:outline-none py-3 px-2"
            placeholder={isRecording ? "Listening... Speak now" : "Ask in Amharic, Oromo or English..."}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && !loading && !isRecording && onSend()}
            disabled={loading || isRecording}
          />

          {/* THE MIC BUTTON - INSIDE THE TEXT BOX */}
          <button
            onClick={isRecording ? stopRecording : startRecording}
            className={`p-2 rounded-full transition-colors ${
              isRecording ? "text-red-500 animate-pulse" : "text-slate-400 hover:text-white"
            }`}
          >
            {isRecording ? <Square size={18} fill="currentColor" /> : <Mic size={20} />}
          </button>

          {/* THE SEND BUTTON - UPDATED WITH PROCESSING STATE */}
          <button
            onClick={onSend}
            disabled={loading || (!input.trim() && !isRecording)}
            className="p-2 ml-1 text-blue-500 hover:text-blue-400 disabled:opacity-20"
          >
            {/* Show spinner if either a normal message is loading OR voice is being processed */}
            {loading ? (
              <div className="flex items-center gap-2">
                <Loader2 size={18} className="animate-spin" />
                <span className="text-[10px] font-medium uppercase tracking-wider animate-pulse">
                </span>
              </div>
            ) : (
              <Send size={18} />
            )}
          </button>
        </div>
      </div>
    </section>
  );
}