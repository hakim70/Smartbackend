import React, { useState, useEffect } from 'react';
import { Camera, Save } from 'lucide-react';
import { useNavigate, useLocation } from 'react-router-dom';
import { updateCamera } from '../../../service/camera_service/camera_service.js';
import { getSectorsMap } from '../../../service/sector_service/SectorService.js';
import '../createCamera/CreateCamera.css'; // Reusing the same CSS

function UpdateCamera() {
    const navigate = useNavigate();
    const location = useLocation();
    const { camera } = location.state || {};

    const [formData, setFormData] = useState({
        id: camera?.id || '',
        url: camera?.url || '',
        referance: camera?.referance || '',
        model: camera?.model || '',
        sector_id: camera?.sector_id || ''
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

            await updateCamera(
                formData.id,
                formData.url,
                formData.referance,
                formData.model,
                formData.sector_id
            );

            alert('Camera updated successfully!');
            navigate('/cameras');
        } catch (error) {
            console.error('Error updating camera:', error);
            alert('Failed to update camera: ' + error.message);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="camera-container">
            <div className="camera-header">
                <h2>
                    <Camera size={24} className="icon" />
                    Update Camera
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
                                    Update Camera
                                </>
                            )}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
}

export default UpdateCamera;
