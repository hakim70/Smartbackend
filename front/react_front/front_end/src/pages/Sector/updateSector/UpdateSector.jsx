import React, { useState, useEffect } from 'react';
import { MapPin, Save, ArrowLeft } from 'lucide-react';
import { useLocation, useNavigate } from 'react-router-dom';
import { updateSector } from '../../../service/sector_service/SectorService.js';
import { toast } from 'react-toastify';
import './UpdateSector.css';

function UpdateSector() {
    const location = useLocation();
    const navigate = useNavigate();
    const { sector } = location.state || {};

    const [formData, setFormData] = useState({
        name: '',
        description: '',
    });
    const [loading, setLoading] = useState(false);

    useEffect(() => {
        if (!sector) {
            navigate('/sectors');
            return;
        }
        setFormData({
            name: sector.name,
            description: sector.description || '',
        });
    }, [sector, navigate]);

    const handleChange = (e) => {
        const { name, value } = e.target;
        setFormData(prev => ({ ...prev, [name]: value }));
    };

    const handleSubmit = async (e) => {
        e.preventDefault();

        if (!formData.name.trim() || !formData.description.trim()) {
            toast.error('Please fill in all fields.');
            return;
        }

        setLoading(true);

        try {
            await updateSector(sector.id, formData.name, formData.description);
            toast.success('Sector updated successfully!');
            navigate('/sectors');
        } catch (error) {
            console.error('Error updating sector:', error);
            toast.error(error.message || 'Failed to update sector');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="sector-form">
            <h2><MapPin /> Update Sector</h2>

            <form onSubmit={handleSubmit}>
                <div className="form-group">
                    <label>Name</label>
                    <input
                        name="name"
                        value={formData.name}
                        onChange={handleChange}
                        required
                    />
                </div>

                <div className="form-group">
                    <label>Description</label>
                    <textarea
                        name="description"
                        value={formData.description}
                        onChange={handleChange}
                        required
                        rows={3}
                    />
                </div>

                <div className="form-actions">
                    <button type="button" onClick={() => navigate('/sectors')}>
                        <ArrowLeft /> Cancel
                    </button>
                    <button type="submit" disabled={loading || !formData.name || !formData.description}>
                        <Save /> {loading ? 'Updating...' : 'Update'}
                    </button>
                </div>
            </form>
        </div>
    );
}

export default UpdateSector;
