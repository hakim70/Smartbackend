import React, { useState, useEffect } from 'react';
import { UserPlus, Save, ArrowLeft } from 'lucide-react';
import { useNavigate, useLocation, useParams } from 'react-router-dom';
import { toast } from 'react-toastify';
import { getAgentById, updateAgent } from '../../../service/agent_service/AgentService.js';
import { getSectorsMap } from '../../../service/sector_service/SectorService.js';
import './UpdateAgent.css';

function UpdateAgent() {
    const navigate = useNavigate();
    const location = useLocation();
    const { id: paramId } = useParams(); // get id from URL if available
    const agent = location.state?.agent;
    // Use the agent's id first, otherwise fallback to param id.
    const id = agent?.id || paramId;

    const [formData, setFormData] = useState({
        fullName: '',
        email: '',
        phoneNumber: '',
        cin: '',
        password: '',
        sector_id: ''
    });

    const [sectors, setSectors] = useState([]);
    const [loading, setLoading] = useState(false);
    const [initialLoading, setInitialLoading] = useState(true);

    useEffect(() => {
        const fetchData = async () => {
            try {
                // If agent data is available in state, use it;
                // otherwise fetch it from the backend using the id.
                if (agent) {
                    setFormData({
                        fullName: agent.fullName || '',
                        email: agent.email || '',
                        phoneNumber: agent.phoneNumber || '',
                        cin: agent.cin || '',
                        password: '',   // leave password blank
                        sector_id: agent.sector_id || ''
                    });
                } else {
                    const agentData = await getAgentById(id);
                    setFormData({
                        fullName: agentData.fullName || '',
                        email: agentData.email || '',
                        phoneNumber: agentData.phoneNumber || '',
                        cin: agentData.cin || '',
                        password: '',
                        sector_id: agentData.sector_id || ''
                    });
                }

                // Fetch sectors regardless of agent data
                const sectorsData = await getSectorsMap();
                setSectors(sectorsData);
            } catch (error) {
                console.error('Error fetching agent or sectors:', error);
                toast.error('Failed to load agent data.');
                navigate('/agents');
            } finally {
                setInitialLoading(false);
            }
        };

        // Only run fetch if id is available.
        if (id) {
            fetchData();
        } else {
            toast.error('No agent ID provided.');
            navigate('/agents');
        }
    }, [id, agent, navigate]);

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);

        // Print form data for debugging
        console.log('Submitting data:', { id, ...formData });

        try {
            const { fullName, email, phoneNumber, cin, password, sector_id } = formData;

            // Pass arguments in the correct order
            if (password) {
                await updateAgent(id, email, cin, sector_id, fullName, phoneNumber, password);
            } else {
                await updateAgent(id, email, cin, sector_id, fullName, phoneNumber, undefined);
            }

            toast.success('Agent updated successfully!');
            navigate('/agents');
        } catch (error) {
            // Improve error logging here
            console.error('Error updating agent:', JSON.stringify(error, null, 2)); // Pretty log the error
            toast.error('Failed to update agent.');
        } finally {
            setLoading(false);
        }
    };


    // Convert sector_id into a number if needed
    const handleChange = (e) => {
        const { name, value } = e.target;
        setFormData(prev => ({
            ...prev,
            [name]: name === 'sector_id' ? Number(value) : value,
        }));
    };

    if (initialLoading) {
        return (
            <div className="loading-container">
                <div>Loading...</div>
            </div>
        );
    }

    if (!agent && !formData.fullName) {
        return (
            <div className="update-agent-container">
                <h2>No agent selected</h2>
                <button onClick={() => navigate('/agents')} className="back-button">
                    <ArrowLeft size={18} className="button-icon" />
                    Back to Agents List
                </button>
            </div>
        );
    }

    return (
        <div className="agent-update-container">
            <div className="agent-header">
                <h2>
                    <UserPlus size={24} className="icon" />
                    Update Agent
                </h2>
                <button onClick={() => navigate('/agents')} className="back-button">
                    <ArrowLeft size={18} className="button-icon" />
                    Back to List
                </button>
            </div>

            <div className="form-container">
                <form onSubmit={handleSubmit}>
                    <div className="form-grid">
                        <div className="form-group">
                            <label htmlFor="fullName">Full Name *</label>
                            <input
                                type="text"
                                id="fullName"
                                name="fullName"
                                value={formData.fullName}
                                onChange={handleChange}
                                placeholder="Enter agent's full name"
                                required
                                minLength={3}
                                maxLength={50}
                            />
                        </div>

                        <div className="form-group">
                            <label htmlFor="email">Email *</label>
                            <input
                                type="email"
                                id="email"
                                name="email"
                                value={formData.email}
                                onChange={handleChange}
                                placeholder="agent@example.com"
                                required
                            />
                        </div>

                        <div className="form-group">
                            <label htmlFor="phoneNumber">Phone Number *</label>
                            <input
                                type="tel"
                                id="phoneNumber"
                                name="phoneNumber"
                                value={formData.phoneNumber}
                                onChange={handleChange}
                                placeholder="+1234567890"
                                required
                                pattern="^\+?[0-9\s\-]+$"
                                title="Enter a valid phone number"
                            />
                        </div>

                        <div className="form-group">
                            <label htmlFor="cin">CIN *</label>
                            <input
                                type="text"
                                id="cin"
                                name="cin"
                                value={formData.cin}
                                onChange={handleChange}
                                placeholder="National ID Number"
                                required
                                minLength={8}
                                maxLength={8}
                            />
                        </div>

                        <div className="form-group">
                            <label htmlFor="password">Password</label>
                            <input
                                type="password"
                                id="password"
                                name="password"
                                value={formData.password}
                                onChange={handleChange}
                                placeholder="••••••••"
                                minLength={8}
                            />
                            <small>Leave blank if you don't want to change the password.</small>
                        </div>

                        <div className="form-group">
                            <label htmlFor="sector_id">Assign to Sector *</label>
                            <select
                                id="sector_id"
                                name="sector_id"
                                value={formData.sector_id}
                                onChange={handleChange}
                                required
                                className="form-select"
                            >
                                <option value="">Select a sector</option>
                                {sectors.map(sector => (
                                    <option key={sector.id} value={sector.id}>
                                        {sector.name}
                                    </option>
                                ))}
                            </select>
                        </div>
                    </div>

                    <div className="form-actions">
                        <button type="submit" className="submit-button" disabled={loading}>
                            {loading ? 'Processing...' : (
                                <>
                                    <Save size={18} className="button-icon" />
                                    Update Agent
                                </>
                            )}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
}

export default UpdateAgent;
