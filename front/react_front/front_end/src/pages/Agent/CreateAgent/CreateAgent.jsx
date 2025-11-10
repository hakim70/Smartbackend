import React, { useState, useEffect } from 'react';
import { UserPlus, Save, ArrowLeft } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { getSectorsMap } from '../../../service/sector_service/SectorService.js';
import { CreateAgent } from '../../../service/agent_service/AgentService.js';
import './CreateAgent.css';

function CreateAgentPage() {
    const navigate = useNavigate();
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

    useEffect(() => {
        const fetchSectors = async () => {
            try {
                const data = await getSectorsMap();
                setSectors(data);
            } catch (error) {
                console.error('Error fetching sectors:', error);
                alert('Failed to load sectors.');
            }
        };

        fetchSectors();
    }, []);

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);

        try {
            await CreateAgent(
                formData.email,
                formData.cin,
                formData.sector_id,
                formData.fullName,
                formData.phoneNumber,
                formData.password
            );

            alert('Agent created successfully!');
            navigate('/agents');
        } catch (error) {
            console.error('Error creating agent:', error);
            alert(error.message || 'Failed to create agent.');
        } finally {
            setLoading(false);
        }
    };

    const handleChange = (e) => {
        const { name, value } = e.target;
        setFormData(prev => ({ ...prev, [name]: value }));
    };

    return (
        <div className="agent-container">
            <div className="agent-header">
                <h2>
                    <UserPlus size={24} className="icon" />
                    Add New Agent
                </h2>
                <button
                    onClick={() => navigate('/agents')}
                    className="back-button"
                >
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
                            <label htmlFor="password">Password *</label>
                            <input
                                type="password"
                                id="password"
                                name="password"
                                value={formData.password}
                                onChange={handleChange}
                                placeholder="••••••••"
                                required
                                minLength={8}
                            />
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
                        <button
                            type="submit"
                            className="submit-button"
                            disabled={loading}
                        >
                            {loading ? (
                                'Processing...'
                            ) : (
                                <>
                                    <Save size={18} className="button-icon" />
                                    Create Agent
                                </>
                            )}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
}

export default CreateAgentPage;
