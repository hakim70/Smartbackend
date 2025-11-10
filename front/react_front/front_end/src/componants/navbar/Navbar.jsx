import React, { useState } from 'react';
import { Search, Bell, Settings, LogOut } from 'lucide-react';
import './Navbar.css';
import {useNavigate} from "react-router-dom";
import {logout} from "../../service/auth_service/AuthService";


function Navbar() {

    const [showSettings, setShowSettings] = useState(false);
    const navigate = useNavigate();

    const handleLogout = () => {
        navigate('/login');
        logout();

    };

    return (
        <header className="navbar">
            <h1>Smart safe vision</h1>

            <div className="navbar-actions">

                <div className="navbar-buttons">


                    <div className="settings-container">
                        <button
                            className="icon-button"
                            onClick={() => setShowSettings(!showSettings)}
                        >
                            <Settings size={20} />
                        </button>

                        {showSettings && (
                            <div className="dropdown-menu">
                                <h3>Settings</h3>
                                <div className="dropdown-item">Profile</div>
                                <div className="dropdown-item">Preferences</div>
                                <div className="dropdown-item">Security</div>
                            </div>
                        )}
                    </div>

                    <button className="logout-button" onClick={handleLogout}>
                        <LogOut size={20} />
                        <span>Logout</span>
                    </button>
                </div>
            </div>
        </header>
    );
}

export default Navbar;