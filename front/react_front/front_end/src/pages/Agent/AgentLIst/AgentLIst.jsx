import React, { useState, useEffect } from 'react';
import { User, Edit, Trash2, Plus } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { getAllAgents, deleteAgent } from '../../../service/agent_service/AgentService.js';
import { getSectorsMap } from '../../../service/sector_service/SectorService.js';
import './AgentList.css';

function AgentList() {
    const navigate = useNavigate();
    const [agents, setAgents] = useState([]);
    const [sectors, setSectors] = useState([]);  // <-- Fetch sectors here
    const [loading, setLoading] = useState(true);
    const [searchTerm, setSearchTerm] = useState('');

    useEffect(() => {
        const fetchData = async () => {
            try {
                const [agentsData, sectorsData] = await Promise.all([
                    getAllAgents(),
                    getSectorsMap()
                ]);
                setAgents(agentsData);
                setSectors(sectorsData);
            } catch (error) {
                console.error('Error fetching data:', error);
            } finally {
                setLoading(false);
            }
        };

        fetchData();
    }, []);

    const handleDelete = async (id) => {
        if (window.confirm('Confirm deletion of this agent?')) {
            try {
                await deleteAgent(id);
                setAgents(prevAgents => prevAgents.filter(agent => agent.id !== id));
            } catch (error) {
                console.error('Error deleting agent:', error);
                alert('Failed to delete agent.');
            }
        }
    };

    const filteredAgents = agents.filter(agent =>
        agent.fullName?.toLowerCase().includes(searchTerm.toLowerCase()) ||
        agent.email?.toLowerCase().includes(searchTerm.toLowerCase())
    );

    // Helper function to find sector name by ID
    const getSectorName = (sectorId) => {
        const sector = sectors.find(s => s.id === sectorId);
        return sector ? sector.name : 'Unassigned';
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
            <div className="header">
                <h2>
                    <User size={24} className="icon" />
                    Agent Management
                </h2>
                <button onClick={() => navigate('/add-agent')} className="add-button">
                    <Plus size={18} />
                    Add Agent
                </button>
            </div>

            <input
                type="text"
                placeholder="Search by name or email..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="search-bar"
            />

            <table className="agent-table">
                <thead>
                <tr>
                    <th>Name</th>
                    <th>Email</th>
                    <th>Phone</th>
                    <th>CIN</th>
                    <th>Sector</th>
                    <th>Actions</th>
                </tr>
                </thead>
                <tbody>
                {filteredAgents.length > 0 ? (
                    filteredAgents.map(agent => (
                        <tr key={agent.id}>
                            <td>{agent.fullName}</td>
                            <td>{agent.email}</td>
                            <td>{agent.phoneNumber}</td>
                            <td>{agent.cin}</td>
                            <td>{getSectorName(agent.sector_id)}</td>
                            <td className="actions">
                                <button
                                    onClick={() => navigate(`/UpdateAgent`, { state: { agent } } )}
                                    className="edit-btn"
                                    title="Edit Agent"
                                >
                                    <Edit size={16} />
                                </button>
                                <button
                                    onClick={() => handleDelete(agent.id)}
                                    className="delete-btn"
                                    title="Delete Agent"
                                >
                                    <Trash2 size={16} />
                                </button>
                            </td>
                        </tr>
                    ))
                ) : (
                    <tr>
                        <td colSpan="6" className="no-data">
                            No agents found
                        </td>
                    </tr>
                )}
                </tbody>
            </table>
        </div>
    );
}

export default AgentList;
