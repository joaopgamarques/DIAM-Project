import React, { useEffect, useState } from 'react';

const API_URL = process.env.REACT_APP_API_URL || '';

function UsersDropdown({ label, onChange, value }) {
    const [users, setUsers] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        fetch(`${API_URL}/network/api/users/`, {
            headers: { 'Content-Type': 'application/json' },
            credentials: 'include',
        })
            .then(response => {
                if (!response.ok) throw new Error('Failed to load users');
                return response.json();
            })
            .then(data => {
                setUsers(data);
                setLoading(false);
            })
            .catch(err => {
                setError(err.message);
                setLoading(false);
            });
    }, []);

    return (
        <div className="form-field">
            <label>{label}</label>
            <select value={value} onChange={onChange} disabled={loading || !!error}>
                {loading ? (
                    <option value="">Loading users...</option>
                ) : error ? (
                    <option value="">Error loading users</option>
                ) : (
                    <>
                        <option value="">Select a user...</option>
                        {users.map(user => (
                            <option key={user.id} value={user.id}>
                                {user.username}
                            </option>
                        ))}
                    </>
                )}
            </select>
        </div>
    );
}

export default UsersDropdown;
