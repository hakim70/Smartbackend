import React, { useEffect, useState } from 'react';
import {
    getNotActiveAgents,
    deleteAgent,
    activateAgent
} from '../../../service/agent_service/AgentService.js';
import { getSectorsMap } from '../../../service/sector_service/SectorService.js';
import { ToastContainer, toast } from 'react-toastify';
import 'react-toastify/dist/ReactToastify.css';

const NotActiveAgentsPage = () => {
    const [agents, setAgents] = useState([]);
    const [sectors, setSectors] = useState([]);
    const [loading, setLoading] = useState(true);
    const [isApproving, setIsApproving] = useState(false); // New state for approval loading
    const [searchTerm, setSearchTerm] = useState('');

    useEffect(() => {
        fetchData();
    }, []);

    const fetchData = async () => {
        try {
            setLoading(true);
            const [agentsData, sectorsData] = await Promise.all([
                getNotActiveAgents(),
                getSectorsMap()
            ]);
            setAgents(agentsData);
            setSectors(sectorsData);
        } catch (error) {
            console.error('Failed to fetch agents or sectors:', error.message);
            toast.error('Failed to load data');
        } finally {
            setLoading(false);
        }
    };

    const handleApprove = async (agent) => {
        try {
            setIsApproving(true); // Set loading to true when approving
            await activateAgent(agent.id);
            toast.success('Agent approved successfully');
            fetchData();
        } catch (error) {
            console.error('Failed to approve agent:', error.message);
            toast.error('Failed to approve agent');
        } finally {
            setIsApproving(false); // Set loading to false when done
        }
    };

    const handleDelete = async (id) => {
        try {
            await deleteAgent(id);
            toast.success('Agent deleted successfully');
            fetchData();
        } catch (error) {
            console.error('Failed to delete agent:', error.message);
            toast.error('Failed to delete agent');
        }
    };

    const filteredAgents = agents.filter(agent =>
        agent.fullName?.toLowerCase().includes(searchTerm.toLowerCase()) ||
        agent.email?.toLowerCase().includes(searchTerm.toLowerCase()) ||
        agent.cin?.toLowerCase().includes(searchTerm.toLowerCase())
    );

    // Helper function to get sector name by sector_id
    const getSectorName = (sectorId) => {
        const sector = sectors.find(s => s.id === sectorId);
        return sector ? sector.name : 'Unassigned'; // Returns 'Unassigned' if sector is not found
    };

    if (loading) {
        return (
            <div className="loading-container">
                <div>Loading...</div>
            </div>
        );
    }

    return (
        <div className="agent-list-container">
            <ToastContainer position="top-center" autoClose={2000} />

            <div className="header">
                <h2>
                    <span className="icon">🧑‍💼</span>
                    Not Activated Agents
                </h2>
            </div>

            <input
                className="search-bar"
                type="text"
                placeholder="Search agents..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
            />

            {filteredAgents.length === 0 ? (
                <div className="no-data">No not activated agents found.</div>
            ) : (
                <table className="agent-table">
                    <thead>
                    <tr>
                        <th>Full Name</th>
                        <th>Email</th>
                        <th>CIN</th>
                        <th>Phone</th>
                        <th>Sector</th> {/* Changed from "Sector ID" to "Sector" */}
                        <th>Actions</th>
                    </tr>
                    </thead>
                    <tbody>
                    {filteredAgents.map((agent) => (
                        <tr key={agent.id}>
                            <td>{agent.fullName}</td>
                            <td>{agent.email}</td>
                            <td>{agent.cin}</td>
                            <td>{agent.phoneNumber}</td>
                            <td>{getSectorName(agent.sector_id)}</td> {/* Display sector name */}
                            <td className="actions">
                                <button
                                    className="edit-btn"
                                    onClick={() => handleApprove(agent)}
                                    title="Approve Agent"
                                    disabled={isApproving} // Disable button while approving
                                >
                                    {isApproving ? 'Approving...' : '✔️'} {/* Show loading text */}
                                </button>
                                <button
                                    className="delete-btn"
                                    onClick={() => handleDelete(agent.id)}
                                    title="Delete Agent"
                                >
                                    🗑️
                                </button>
                            </td>
                        </tr>
                    ))}
                    </tbody>
                </table>
            )}
        </div>
    );
};

export default NotActiveAgentsPage;
