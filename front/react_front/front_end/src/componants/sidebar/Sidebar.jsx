import React, { useEffect, useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import {  Users, Map, Cctv,Monitor, Fingerprint } from 'lucide-react';
import { FaArrowLeft, FaArrowRight } from 'react-icons/fa';
import './Sidebar.css';
import Logo from '../logo/logo.jsx';
import { getRole } from "../../service/auth_service/AuthService.js";

function NavLink({ to, icon: Icon, children }) {
    const location = useLocation();
    const isActive = location.pathname === to;

    return (
        <Link to={to} className={`nav-link ${isActive ? 'active' : ''}`}>
            <Icon size={20} />
            <span>{children}</span>
        </Link>
    );
}

function Sidebar({isSidebarVisible,setIsSidebarVisible}) {
    const [role, setRole] = useState(null);

    useEffect(() => {
        const fetchRole = async () => {
            try {
                const userRole = await getRole();
                setRole(userRole);
            } catch (error) {
                console.error('Error fetching role:', error);
            }
        };

        fetchRole();
    }, []);

    if (!role) {
        return null; // or maybe a spinner
    }

    // Function to toggle sidebar visibility
    const toggleSidebar = () => {
        setIsSidebarVisible(!isSidebarVisible);
    };

    return (
        <div className={`sidebar ${isSidebarVisible ? '' : 'hidden'}`}>
            {/* Circular toggle button */}
            <button className="toggle-sidebar-btn" onClick={toggleSidebar}>
                {isSidebarVisible ? <FaArrowLeft size={20} /> : <FaArrowRight size={20} />}
            </button>
            <div className="sidebar-header">
                <Logo />
            </div>

            <nav className="nav-menu">
                {role === 'ADMIN' && (
                    <>
                        <NavLink to="/supervisors" icon={Users}>SupervisorList</NavLink>
                        <NavLink to="/NotActiveAgent" icon={Cctv}>OnHoldAgents</NavLink>
                        <NavLink to="/LogPage" icon={Fingerprint}>Logs</NavLink>

                    </>
                )}

                {role === 'SUPERVISOR' && (
                    <>

                        <NavLink to="/sectors" icon={Map}>SectorList</NavLink>

                        <NavLink to="/agents" icon={Users}>Agents</NavLink>

                        <NavLink to="/cameras" icon={Cctv}>Cameras</NavLink>

                        <NavLink to="/WatchRoom" icon={Monitor}> Control Room </NavLink>/
                    </>
                )}
            </nav>
        </div>
    );
}

export default Sidebar;