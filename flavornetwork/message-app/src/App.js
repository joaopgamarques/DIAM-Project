import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import UsersDropdown from './UsersDropdown';
import MessagesPage from './MessagesPage';
import './App.css';

const API_URL = process.env.REACT_APP_API_URL || '';
const BACKEND_URL = process.env.REACT_APP_BACKEND_URL || 'http://127.0.0.1:8000';

function App() {
  const [senderId, setSenderId] = useState('');
  const [receiverId, setReceiverId] = useState('');
  const [message, setMessage] = useState('');
  const [statusMessage, setStatusMessage] = useState('');
  const [statusType, setStatusType] = useState('success');

  const handleMessageSend = () => {
    if (!senderId || !receiverId || !message.trim()) {
      setStatusType('error');
      setStatusMessage('Please fill in all fields.');
      setTimeout(() => setStatusMessage(''), 3000);
      return;
    }

    const messageData = {
      sender: senderId,
      receiver: receiverId,
      message: message
    };

    fetch(`${API_URL}/network/api/messages/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include',
      body: JSON.stringify(messageData)
    })
    .then(response => {
      if (!response.ok) throw new Error('Network response was not ok');
      return response.json();
    })
    .then(() => {
      setStatusType('success');
      setStatusMessage('Message sent successfully!');
      setMessage('');
      setTimeout(() => setStatusMessage(''), 3000);
    })
    .catch(() => {
      setStatusType('error');
      setStatusMessage('Failed to send message. Please try again.');
      setTimeout(() => setStatusMessage(''), 3000);
    });
  };

  return (
    <Router>
      <div className="app-wrapper">
        {/* Header */}
        <header className="app-header">
          <div className="header-content">
            <Link to="/" className="header-brand">
              <div className="header-logo">&#9993;</div>
              <div>
                <p className="header-title">Message Center</p>
                <p className="header-subtitle">Flavor Network</p>
              </div>
            </Link>
            <a href={`${BACKEND_URL}/network/`} className="header-back">
              &#8592; Back to app
            </a>
          </div>
        </header>

        {/* Main Content */}
        <main className="app-main">
          <Routes>
            <Route path="/messages/:userId" element={<MessagesPage />} />
            <Route path="*" element={
              <>
                {/* Compose Card */}
                <div className="compose-card">
                  <h2 className="compose-card-title">
                    <span className="icon">&#9993;</span>
                    New Message
                  </h2>

                  <div className="user-selectors">
                    <UsersDropdown
                      label="From"
                      value={senderId}
                      onChange={e => setSenderId(e.target.value)}
                    />
                    <UsersDropdown
                      label="To"
                      value={receiverId}
                      onChange={e => setReceiverId(e.target.value)}
                    />
                  </div>

                  <div className="form-field message-field">
                    <label>Message</label>
                    <textarea
                      value={message}
                      onChange={e => setMessage(e.target.value)}
                      placeholder="Write your message here..."
                      rows="4"
                    />
                  </div>

                  <div className="compose-actions">
                    <Link
                      to={senderId ? `/messages/${senderId}` : '#'}
                      className="btn-view"
                      onClick={e => !senderId && e.preventDefault()}
                    >
                      &#128172; View Messages
                    </Link>
                    <button
                      type="button"
                      className="btn-send"
                      onClick={handleMessageSend}
                    >
                      &#10148; Send Message
                    </button>
                  </div>
                </div>

                {/* Status Alert */}
                {statusMessage && (
                  <div className={`status-alert ${statusType}`}>
                    {statusType === 'success' ? '\u2713' : '\u2717'} {statusMessage}
                  </div>
                )}
              </>
            } />
          </Routes>
        </main>

        {/* Footer */}
        <footer className="app-footer">
          <p>Flavor Network &copy; {new Date().getFullYear()} — Message Center</p>
        </footer>
      </div>
    </Router>
  );
}

export default App;
