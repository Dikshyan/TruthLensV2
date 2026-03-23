import React, { useState, useRef, useEffect } from 'react';
import ChatMessage from './components/ChatMessage';
import ChatInput from './components/ChatInput';
import './App.css';

const WELCOME_MESSAGE = {
  id: 'welcome',
  sender: 'bot',
  type: 'text',
  text: 'Welcome to TruthLens! Paste a claim or ask me to fact-check something on this page.',
};

export default function App() {
  const [messages, setMessages] = useState([WELCOME_MESSAGE]);
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSend = (text) => {
    const userMessage = {
      id: Date.now().toString(),
      sender: 'user',
      type: 'text',
      text,
    };
    setMessages((prev) => [...prev, userMessage]);
    setIsLoading(true);
    fetchBotResponse(userMessage);
  };

  async function fetchBotResponse(userMessage) {
    try {
      const response = await fetch("http://localhost:8000/api/check", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: userMessage.text }),  // ← fixed: was "message"
      });

      if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);

      const data = await response.json();

      // Bot message carries the full structured result — ChatMessage will render it
      const botMessage = {
        id: Date.now().toString(),
        sender: 'bot',
        type: 'result',   // ← signals ChatMessage to render rich UI
        result: {
          score: data.score,
          verdict: data.verdict,
          explanation: data.explanation,
          keywords: data.keywords,
          entities: data.entities,
          sentiment: data.sentiment,
          sources: data.sources,
          claims: data.claims,
          suggestions: data.suggestions,
        },
      };

      setMessages((prev) => [...prev, botMessage]);

    } catch (error) {
      console.error("Error:", error);
      setMessages((prev) => [
        ...prev,
        {
          id: Date.now().toString(),
          sender: 'bot',
          type: 'text',
          text: "Sorry, I couldn't process your request. Please try again.",
        },
      ]);
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <div className="chat-container">
      {/* Header */}
      <header className="chat-header">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 rounded-lg bg-indigo-500 flex items-center justify-center">
            <span className="text-white text-xs font-bold">TL</span>
          </div>
          <div>
            <h1 className="text-base font-semibold text-zinc-100 leading-tight">TruthLens</h1>
            <p className="text-xs text-zinc-400">AI Fact Checker</p>
          </div>
        </div>
      </header>

      {/* Messages */}
      <div className="chat-messages">
        {messages.map((msg) => (
          <ChatMessage key={msg.id} message={msg} />
        ))}
        {isLoading && (
          <div className="flex justify-start mb-3">
            <div className="shrink-0 w-8 h-8 rounded-full bg-indigo-500 flex items-center justify-center mr-2 mt-1">
              <span className="text-white text-xs font-bold">TL</span>
            </div>
            <div className="bg-zinc-700 text-zinc-100 px-4 py-3 rounded-2xl rounded-bl-md">
              <div className="typing-indicator">
                <span></span><span></span><span></span>
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <ChatInput onSend={handleSend} disabled={isLoading} />
    </div>
  );
}