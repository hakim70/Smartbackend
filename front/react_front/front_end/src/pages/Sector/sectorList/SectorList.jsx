import React, { useState, useEffect } from 'react';
import { Edit, Trash2, MapPin, Plus } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { getSectors, deleteSector } from '../../../service/sector_service/SectorService.js';
import { toast } from 'react-toastify';
import './SectorList.css';

function SectorList() {
    const navigate = useNavigate();
    const [sectors, setSectors] = useState([]);
    const [loading, setLoading] = useState(true);
    const [searchTerm, setSearchTerm] = useState('');

    useEffect(() => {
        const fetchData = async () => {
            try {
                const data = await getSectors();
                setSectors(data);
            } catch (error) {
                console.error('Error fetching sectors:', error);
            } finally {
                setLoading(false);
            }
        };

        fetchData();
    }, []);

    const handleDelete = async (id) => {
        if (window.confirm('Are you sure you want to delete this sector?')) {
            try {
                await deleteSector(id);

                const updatedSectors = sectors.filter(sector => sector.id !== id);
                setSectors(updatedSectors);

                toast.success('Sector deleted successfully');
            } catch (error) {
                console.error('Error deleting sector:', error);
                toast.error(error.message || 'Failed to delete sector');
            }
        }
    };

    const filteredSectors = sectors.filter(sector =>
        sector.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
        sector.description.toLowerCase().includes(searchTerm.toLowerCase())
    );

    if (loading) {
        return (
            <div className="loading-container">
                <div className="loading">Loading sectors...</div>
            </div>
        );
    }

    return (
        <div className="sector-container">
            <div className="sector-header">
                <h2>
                    <MapPin size={24} className="icon" />
                    Sector Management
                </h2>
                <button
                    onClick={() => navigate('/AddSector')}
                    className="add-button"
                >
                    <Plus size={18} className="button-icon" />
                    Add Sector
                </button>
            </div>

            <div className="search-bar">
                <input
                    type="text"
                    placeholder="Search sectors..."
                    value={searchTerm}
                    onChange={(e) => setSearchTerm(e.target.value)}
                />
            </div>

            <div className="table-container">
                <table className="sector-table">
                    <thead>
                    <tr>
                        <th>Name</th>
                        <th>Description</th>
                        <th>Actions</th>
                    </tr>
                    </thead>
                    <tbody>
                    {filteredSectors.length > 0 ? (
                        filteredSectors.map((sector) => (
                            <tr key={sector.id}>
                                <td>{sector.name}</td>
                                <td>{sector.description}</td>
                                <td className="actions">
                                    <button
                                        onClick={() => navigate('/UpdateSector', { state: { sector } })}
                                        className="edit-btn"
                                    >
                                        <Edit size={16} />
                                    </button>
                                    <button
                                        onClick={() => handleDelete(sector.id)}
                                        className="delete-btn"
                                    >
                                        <Trash2 size={16} />
                                    </button>
                                </td>
                            </tr>
                        ))
                    ) : (
                        <tr>
                            <td colSpan="3" className="no-data">
                                No sectors found
                            </td>
                        </tr>
                    )}
                    </tbody>
                </table>
            </div>
        </div>
    );
}

export default SectorList;
