import '../styles/App.css';

export default function Message({ text, sender, data }) {
  return (
    <div className={`message ${sender}`}>
      <div className="message-content">
        {text}
        {data && (
          <div className="data-display">
            {data.XAU_USD && <p>Gold: ${data.XAU_USD}/oz</p>}
            {data.USD_EUR && <p>EUR: {data.USD_EUR}</p>}
            {data.USD_GBP && <p>GBP: {data.USD_GBP}</p>}
          </div>
        )}
      </div>
    </div>
  );
}