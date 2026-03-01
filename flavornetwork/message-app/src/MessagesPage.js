import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import './App.css';

const API_URL = process.env.REACT_APP_API_URL || '';

function MessagesPage() {
    const { userId } = useParams();
    const [messages, setMessages] = useState([]);
    const [username, setUsername] = useState('');
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        setLoading(true);
        setError('');

        Promise.all([
            fetch(`${API_URL}/network/api/users/${userId}/`, {
                headers: { 'Content-Type': 'application/json' },
                credentials: 'include',
            }).then(res => {
                if (!res.ok) throw new Error('Failed to load user');
                return res.json();
            }),
            fetch(`${API_URL}/network/api/messages/by_user/?user_id=${userId}`, {
                headers: { 'Content-Type': 'application/json' },
                credentials: 'include',
            }).then(res => {
                if (!res.ok) throw new Error('Failed to load messages');
                return res.json();
            })
        ])
        .then(([userData, messagesData]) => {
            setUsername(userData.username);
            const sortedMessages = messagesData.sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp));
            setMessages(sortedMessages);
            setLoading(false);
        })
        .catch(err => {
            setError(err.message);
            setLoading(false);
        });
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
                {!loading && !error && (
                    <span className="message-count">
                        {messages.length} message{messages.length !== 1 ? 's' : ''}
                    </span>
                )}
            </div>

            {/* Message list */}
            <div className="messages-body">
                {loading ? (
                    <div className="messages-empty">
                        <div className="icon">&#9203;</div>
                        <h4>Loading messages...</h4>
                    </div>
                ) : error ? (
                    <div className="messages-empty">
                        <div className="icon">&#9888;</div>
                        <h4>Something went wrong</h4>
                        <p>{error}. Please try again later.</p>
                    </div>
                ) : messages.length > 0 ? (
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
