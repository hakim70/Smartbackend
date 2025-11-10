import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';


import LoginPage from './pages/login_page/LoginPage';
import AppLayout from "./layout/appLayout/AppLayout.jsx";

import UpdateSupervisor from "./pages/Supervisor/updateSupervisor/UpdateSupervisor.jsx";
import SupervisorList from "./pages/Supervisor/SupervisorList/SupervisorList.jsx";
import AddSupervisor from "./pages/Supervisor/CreateSupervisor/CreateSupervisor.jsx";

import AgentList from "./pages/Agent/AgentLIst/AgentLIst.jsx";
import UpdateAgent from "./pages/Agent/UpdateAgent/UpdateAgent.jsx";
import CreateAgent from "./pages/Agent/CreateAgent/CreateAgent.jsx";
import NotActiveAgentsPage from "./pages/Agent/NotActiveAgentList/NotActiveAgent.jsx";

import { ToastContainer } from 'react-toastify';
import 'react-toastify/dist/ReactToastify.css';
import CreateSector from "./pages/Sector/createSector/CreateSector.jsx";
import UpdateSector from "./pages/Sector/updateSector/UpdateSector.jsx";
import SectorList from "./pages/Sector/sectorList/SectorList.jsx";

import CreateCamera from "./pages/camera/createCamera/CreateCamera.jsx";
import UpdateCamera from "./pages/camera/updateCamera/UpdateCamera.jsx";
import CameraList from "./pages/camera/cameraList/CameraList.jsx";
import AdminRoute from "./Route/AdminRoute.jsx";
import SupervisorRoute from "./Route/SupervisorRoute.jsx";
import AgentRoute from "./Route/AgentRoute.jsx";
import WatchRoom from "./pages/watch_room/WatchRoom.jsx";
import LogPage from "./pages/LogPage/LogPage.jsx";

function App() {
    return (
        <Router basename="/app">
            <ToastContainer />
            <Routes>
                {/* LOGIN ROUTE */}
                <Route path="/login" element={<LoginPage />} />

                {/* Redirect to login if user accesses root */}
                <Route path="/" element={<Navigate to="/login" />} />

                {/* Protected Routes (AppLayout) */}
                <Route path="/" element={<AppLayout />}>
                    {/* ADMIN ROUTES */}
                    <Route element={<AdminRoute />}>
                        <Route path="AddSupervisor" element={<AddSupervisor />} />
                        <Route path="UpdateSupervisor" element={<UpdateSupervisor />} />
                        <Route path="supervisors" element={<SupervisorList />} />
                        <Route path="NotActiveAgent" element={<NotActiveAgentsPage />} />
                        <Route path="LogPage" element={<LogPage />}  />
                    </Route>

                    {/* SUPERVISOR ROUTES */}
                    <Route element={<SupervisorRoute />}>
                        <Route path="AddSector" element={<CreateSector />} />
                        <Route path="UpdateSector" element={<UpdateSector />} />
                        <Route path="sectors" element={<SectorList />} />

                        <Route path="AddAgent" element={<CreateAgent />} />
                        <Route path="UpdateAgent" element={<UpdateAgent />} />
                        <Route path="agents" element={<AgentList />} />

                        <Route path="AddCamera" element={<CreateCamera />} />
                        <Route path="UpdateCamera" element={<UpdateCamera />} />
                        <Route path="cameras" element={<CameraList />} />

                        <Route path="WatchRoom" element={<WatchRoom />} />


                    </Route>

                    {/* AGENT ROUTES */}
                    <Route element={<AgentRoute />}>
                        <Route path="WatchRoom" element={<WatchRoom />} />
                    </Route>
                </Route>
            </Routes>
        </Router>
    );
}

export default App;
