import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import './App.css';

function MessagesPage() {
    const { userId } = useParams();
    const [messages, setMessages] = useState([]);
    const [username, setUsername] = useState('');

    useEffect(() => {
        fetch(`http://127.0.0.1:8000/network/api/users/${userId}`, {
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Token ${localStorage.getItem('token')}`
            }
        })
        .then(response => response.json())
        .then(data => setUsername(data.username))
        .catch(console.error);

        fetch(`http://127.0.0.1:8000/network/api/messages/by_user/?user_id=${userId}`, {
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Token ${localStorage.getItem('token')}`
            }
        })
        .then(response => response.json())
        .then(data => {
            const sortedMessages = data.sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp));
            setMessages(sortedMessages);
        })
        .catch(console.error);
    }, [userId]);

    const formatDate = (timestamp) => {
        const date = new Date(timestamp);
        const now = new Date();
        const diffDays = Math.floor((now - date) / (1000 * 60 * 60 * 24));

        const time = date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

        if (diffDays === 0) return `Today at ${time}`;
        if (diffDays === 1) return `Yesterday at ${time}`;
        if (diffDays < 7) return `${diffDays} days ago`;
        return date.toLocaleDateString([], { day: 'numeric', month: 'short', year: 'numeric' }) + ` at ${time}`;
    };

    return (
        <div className="messages-card">
            {/* Header */}
            <div className="messages-header">
                <h2>
                    &#128172; Messages
                    {username && <span className="user-badge">@{username}</span>}
                </h2>
                <span className="message-count">
                    {messages.length} message{messages.length !== 1 ? 's' : ''}
                </span>
            </div>

            {/* Message list */}
            <div className="messages-body">
                {messages.length > 0 ? (
                    messages.map(message => (
                        <div key={message.id} className="message-bubble">
                            <div className="message-meta">
                                <div className="message-participants">
                                    <span className="sender">{message.sender_details.username}</span>
                                    <span className="arrow">&#10148;</span>
                                    <span className="receiver">{message.receiver_details.username}</span>
                                </div>
                                <span className="message-time">{formatDate(message.timestamp)}</span>
                            </div>
                            <p className="message-text">{message.message}</p>
                        </div>
                    ))
                ) : (
                    <div className="messages-empty">
                        <div className="icon">&#128172;</div>
                        <h4>No messages yet</h4>
                        <p>Send a message to start the conversation.</p>
                    </div>
                )}
            </div>

            {/* Footer with back button */}
            <div className="messages-footer">
                <Link to="/" className="btn-back">
                    &#8592; Back to compose
                </Link>
            </div>
        </div>
    );
}

export default MessagesPage;
