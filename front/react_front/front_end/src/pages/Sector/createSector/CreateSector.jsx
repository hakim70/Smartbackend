import React, { useState } from 'react';
import { MapPin, Save, Factory } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { createSector } from '../../../service/sector_service/SectorService.js';
import './CreateSector.css';
import { toast } from 'react-toastify'; // << Add this

function CreateSector() {
    const navigate = useNavigate();
    const [formData, setFormData] = useState({
        name: '',
        description: '',
    });
    const [loading, setLoading] = useState(false);

    const handleChange = (e) => {
        const { name, value } = e.target;
        setFormData(prev => ({ ...prev, [name]: value }));
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);

        try {
            await createSector(formData.name, formData.description);
            toast.success('Sector created successfully!'); // << Use toast
            navigate('/sectors');
        } catch (error) {
            console.error('Error creating sector:', error);
            toast.error('Failed to create sector'); // << Use toast
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="sector-container">
            <div className="sector-header">
                <h2>
                    <MapPin size={24} className="icon" />
                    Add New Sector
                </h2>
                <button
                    onClick={() => navigate('/sectors')}
                    className="back-button"
                >
                    <Factory size={18} className="button-icon" />
                    Back to List
                </button>
            </div>

            <div className="form-container">
                <form onSubmit={handleSubmit}>
                    <div className="form-grid">
                        <div className="form-group">
                            <label htmlFor="name">Sector Name *</label>
                            <input
                                type="text"
                                id="name"
                                name="name"
                                value={formData.name}
                                onChange={handleChange}
                                placeholder="e.g., North Wing"
                                required
                                minLength={3}
                                maxLength={50}
                            />
                        </div>

                        <div className="form-group">
                            <label htmlFor="description">Description </label>
                            <textarea
                                id="description"
                                name="description"
                                value={formData.description}
                                onChange={handleChange}
                                placeholder="Describe the sector and its coverage area"
                                rows={3}
                                maxLength={500}
                            />
                        </div>
                    </div>

                    <div className="form-actions">
                        <button
                            type="submit"
                            className="submit-button"
                            disabled={loading || !formData.name || !formData.description}
                        >
                            {loading ? (
                                'Processing...'
                            ) : (
                                <>
                                    <Save size={18} className="button-icon" />
                                    Create Sector
                                </>
                            )}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
}

export default CreateSector;
