import React, { useState, useEffect } from 'react';
import { Camera, Save, ArrowLeft } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { CreateCamera } from '../../../service/camera_service/camera_service.js';
import { getSectorsMap } from '../../../service/sector_service/SectorService.js';
import './CreateCamera.css';

function AddCamera() {
    const navigate = useNavigate();
    const [formData, setFormData] = useState({
        url: '',
        referance: '',
        model: '',
        sector_id: ''
    });
    const [sectors, setSectors] = useState([]);
    const [loading, setLoading] = useState(false);

    useEffect(() => {
        const fetchSectors = async () => {
            try {
                const sectorData = await getSectorsMap();
                setSectors(sectorData);
            } catch (error) {
                console.error('Error fetching sectors:', error);
                alert('Failed to load sectors');
            }
        };

        fetchSectors();
    }, []);

    const handleChange = (e) => {
        const { name, value } = e.target;
        setFormData(prev => ({ ...prev, [name]: value }));
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);

        try {
            if (!formData.url || !formData.referance || !formData.model || !formData.sector_id) {
                alert('Please fill all fields.');
                setLoading(false);
                return;
            }

            await CreateCamera(
                formData.url,
                formData.referance,
                formData.model,
                true, // activated: true by default
                formData.sector_id
            );

            alert('Camera added successfully!');
            navigate('/cameras');
        } catch (error) {
            console.error('Error adding camera:', error);
            alert('Failed to add camera: ' + error.message);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="camera-container">
            <div className="camera-header">
                <h2>
                    <Camera size={24} className="icon" />
                    Add New Camera
                </h2>
                <button
                    onClick={() => navigate('/cameras')}
                    className="back-button"
                >
                   Camera list

                </button>
            </div>

            <div className="form-container">
                <form onSubmit={handleSubmit}>
                    <div className="form-grid">
                        <div className="form-group">
                            <label htmlFor="url">Camera URL *</label>
                            <input
                                type="text"
                                id="url"
                                name="url"
                                value={formData.url}
                                onChange={handleChange}
                                placeholder="e.g., rtsp://192.168.1.100:554/stream"
                                required
                            />
                        </div>

                        <div className="form-group">
                            <label htmlFor="referance">Reference *</label>
                            <input
                                type="text"
                                id="referance"
                                name="referance"
                                value={formData.referance}
                                onChange={handleChange}
                                placeholder="e.g., Entrance Cam 01"
                                required
                            />
                        </div>

                        <div className="form-group">
                            <label htmlFor="model">Model *</label>
                            <input
                                type="text"
                                id="model"
                                name="model"
                                value={formData.model}
                                onChange={handleChange}
                                placeholder="e.g., Hikvision DS-2CD2087G2-L"
                                required
                            />
                        </div>

                        <div className="form-group">
                            <label htmlFor="sector_id">Sector *</label>
                            <select
                                id="sector_id"
                                name="sector_id"
                                value={formData.sector_id}
                                onChange={handleChange}
                                required
                            >
                                <option value="">Select a sector</option>
                                {sectors.map((sector) => (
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
                                    Add Camera
                                </>
                            )}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
}

export default AddCamera;
