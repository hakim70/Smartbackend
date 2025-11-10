import React, {useState} from 'react';
import { Outlet } from 'react-router-dom';
import Sidebar from '../../componants/sidebar/Sidebar';
import Navbar from '../../componants/navbar/Navbar.jsx';

function AppLayout() {
    const [isSidebarVisible, setIsSidebarVisible] = useState(true);

    return (
        <div className="app-layout" style={{ display: 'flex', height: '100vh' }}>
            <Sidebar isSidebarVisible={isSidebarVisible} setIsSidebarVisible={setIsSidebarVisible} />
            <div
                className="main-content"
                style={{
                    flex: 1,
                    display: 'flex',
                    flexDirection: 'column',
                    marginLeft: isSidebarVisible ? '16rem' : '0',
                    transition: 'margin-left 0.3s ease-in-out'
                }}
            >
                <Navbar />
                <div className="page-content" style={{ flex: 1, padding: '1rem' }}>
                    <Outlet />
                </div>
            </div>
        </div>
    );
}

export default AppLayout;
