// services/loginService.js
import { jwtDecode } from 'jwt-decode';

//const API_URL = window.location.hostname === "localhost" ? "http://localhost:8005" : "http://192.168.1.16:8005"; // Replace with your backend URL

const API_URL = import.meta.env.VITE_API_GATEWAY_AUTHENTICATOR;

export const login = async (email, password) => {
    const response = await fetch(`${API_URL}/login`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/x-www-form-urlencoded',
        },
        body: new URLSearchParams({
            grant_type: 'password',
            username: email,
            password: password,
            scope: '',
            client_id: '',
            client_secret: '',
        }),
    });

    if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Login failed');
    }

    const data = await response.json();

    const decodedToken = jwtDecode(data.access_token);

    if (!decodedToken.isActive) {
        throw new Error('This account is still on hold, please contact the administrator');
    }

    localStorage.setItem('accessToken', data.access_token); // Store the token for later use
    return data;
};


export const logout = () => {
    localStorage.removeItem('accessToken');
};


export const getAccessToken = () => {
    return localStorage.getItem('accessToken');
};


export const isAuthenticated = () => {
    return !!getAccessToken(); // Returns true if accessToken exists
};




export const refreshToken = async () => {
    const response = await fetch(`${API_URL}/refresh-token`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            refreshToken: localStorage.getItem('refreshToken'), // Assuming you store refresh tokens
        }),
    });

    if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Token refresh failed');
    }

    const data = await response.json();
    localStorage.setItem('accessToken', data.access_token);
    return data;
};


export const getRole = () => {
    const token = getAccessToken();
    if (!token) return null;

    const decoded = jwtDecode(token);
    return decoded.role || null;
};




export function getEmailFromToken() {
    const token = localStorage.getItem('accessToken');
    if (!token) return null;

    try {
        const decoded = jwtDecode(token);
        return decoded.sub || null;
    } catch (error) {
        console.error('Failed to decode token:', error);
        return null;
    }
}

