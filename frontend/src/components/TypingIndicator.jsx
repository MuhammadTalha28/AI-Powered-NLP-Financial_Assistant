import '../styles/App.css';

export default function TypingIndicator() {
  return (
    <div className="message bot">
      <div className="typing-indicator">
        <span></span>
        <span></span>
        <span></span>
      </div>
    </div>
  );
}