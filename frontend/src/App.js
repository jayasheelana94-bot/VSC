import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './App.css';

function App() {
  const [customerId, setCustomerId] = useState('customer1');
  const [message, setMessage] = useState('');
  const [messages, setMessages] = useState([]);
  const [conversations, setConversations] = useState([]);

  useEffect(() => {
    fetchConversations();
  }, [customerId]);

  const fetchConversations = async () => {
    try {
      const res = await axios.get(`http://localhost:8000/conversations/${customerId}`);
      setConversations(res.data);
      // Load the latest active conversation
      const activeConv = res.data.find(c => c.status === 'active');
      if (activeConv) {
        setMessages(activeConv.messages);
      } else {
        setMessages([]);
      }
    } catch (error) {
      console.error('Error fetching conversations:', error);
    }
  };

  const sendMessage = async () => {
    if (!message.trim()) return;
    try {
      const res = await axios.post('http://localhost:8000/chat', { customer_id: customerId, message });
      const newMessages = [...messages, { sender: 'customer', content: message }, { sender: 'agent', content: res.data.response }];
      setMessages(newMessages);
      setMessage('');
      if (res.data.escalated) {
        alert('Your query has been escalated to a human agent.');
      }
    } catch (error) {
      console.error('Error sending message:', error);
    }
  };

  return (
    <div className="App">
      <h1>AI Customer Service Chat</h1>
      <div className="customer-id">
        <label>Customer ID: </label>
        <input
          type="text"
          value={customerId}
          onChange={(e) => setCustomerId(e.target.value)}
        />
        <button onClick={fetchConversations}>Load</button>
      </div>
      <div className="chat-container">
        <div className="messages">
          {messages.map((msg, idx) => (
            <div key={idx} className={`message ${msg.sender}`}>
              <strong>{msg.sender === 'customer' ? 'You' : 'Agent'}:</strong> {msg.content}
            </div>
          ))}
        </div>
        <div className="input-container">
          <input
            type="text"
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
            placeholder="Type your message..."
          />
          <button onClick={sendMessage}>Send</button>
        </div>
      </div>
    </div>
  );
}

export default App;