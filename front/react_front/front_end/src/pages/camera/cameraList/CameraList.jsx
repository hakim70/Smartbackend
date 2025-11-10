import React, { useState, useEffect } from 'react';
import { Camera, Edit, Trash2, Plus, ChevronLeft, ChevronRight, Play } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { getAllCameras, deleteCamera, startCamera } from '../../../service/camera_service/camera_service.js'; // Assuming you have startCamera function
import './CameraList.css';
import { toast } from 'react-toastify';
import 'react-toastify/dist/ReactToastify.css';



function CameraList() {
    const navigate = useNavigate();
    const [cameras, setCameras] = useState([]);
    const [loading, setLoading] = useState(true);
    const [searchTerm, setSearchTerm] = useState('');

    // Pagination state
    const [currentPage, setCurrentPage] = useState(1);
    const [itemsPerPage] = useState(5);

    useEffect(() => {
        const fetchData = async () => {
            try {
                const data = await getAllCameras();
                setCameras(data);
            } catch (error) {
                console.error('Error fetching cameras:', error);
            } finally {
                setLoading(false);
            }
        };

        fetchData();
    }, []);

    const handleDelete = async (id) => {
        if (window.confirm('Confirm deletion of this camera?')) {
            try {
                await deleteCamera(id);
                setCameras(prevCameras => prevCameras.filter(camera => camera.id !== id));
            } catch (error) {
                console.error('Error deleting camera:', error);
            }
        }
    };

    const handleStart = async (id) => {
        try {
            await startCamera(id);
            setCameras(prevCameras =>
                prevCameras.map(camera =>
                    camera.id === id ? { ...camera, activated: true } : camera
                )
            );
            toast.success('Camera started successfully!', {
                position: 'top-right',
                autoClose: 3000,
                hideProgressBar: false,
                closeOnClick: true,
                pauseOnHover: true,
                draggable: true,
                progress: undefined,
            });
        } catch (error) {
            console.error('Error starting camera:', error);
            toast.error('Failed to start camera. Please try again.', {
                position: 'top-right',
                autoClose: 3000,
                hideProgressBar: false,
                closeOnClick: true,
                pauseOnHover: true,
                draggable: true,
                progress: undefined,
            });
        }
    };


    const filteredCameras = cameras.filter(camera =>
        (camera.referance?.toLowerCase() || '').includes(searchTerm.toLowerCase()) ||
        (camera.url?.toLowerCase() || '').includes(searchTerm.toLowerCase())
    );

    // Get current items for pagination
    const indexOfLastCamera = currentPage * itemsPerPage;
    const indexOfFirstCamera = indexOfLastCamera - itemsPerPage;
    const currentCameras = filteredCameras.slice(indexOfFirstCamera, indexOfLastCamera);

    // Change page
    const paginate = (pageNumber) => setCurrentPage(pageNumber);
    const nextPage = () => setCurrentPage(prev => Math.min(prev + 1, Math.ceil(filteredCameras.length / itemsPerPage)));
    const prevPage = () => setCurrentPage(prev => Math.max(prev - 1, 1));

    if (loading) {
        return (
            <div className="loading-container">
                <div>Loading...</div>
            </div>
        );
    }

    return (
        <div className="camera-list-container">
            <div className="header">
                <h2>
                    <Camera size={24} className="icon" />
                    Camera Management
                </h2>
                <button onClick={() => navigate('/AddCamera')} className="add-button">
                    <Plus size={18} />
                    Add Camera
                </button>
            </div>

            <input
                type="text"
                placeholder="Search by reference or URL..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="search-bar"
            />

            <table className="camera-table">
                <thead>
                <tr>
                    <th>Reference</th>
                    <th>URL</th>
                    <th>Status</th>
                    <th>Actions</th>
                </tr>
                </thead>
                <tbody>
                {currentCameras.length > 0 ? (
                    currentCameras.map(camera => (
                        <tr key={camera.id}>
                            <td>{camera.referance}</td>
                            <td>{camera.url}</td>
                            <td>
                                <span className={`status-badge ${camera.activated ? 'online' : 'offline'}`}>
                                    {camera.activated ? 'Online' : 'Offline'}
                                </span>
                            </td>
                            <td className="actions">
                                {/* Edit Button */}
                                <button
                                    onClick={() => navigate(`/UpdateCamera`, { state: { camera } } )}
                                    className="edit-btn"
                                    title="Edit Camera"
                                >
                                    <Edit size={16} />
                                </button>

                                {/* Start Camera Button */}
                                <button
                                    onClick={() => handleStart(camera.id)}
                                    className="start-btn"
                                    title="Start Camera"
                                    disabled={camera.activated}
                                >
                                    <Play size={16} />
                                </button>

                                {/* Delete Button */}
                                <button
                                    onClick={() => handleDelete(camera.id)}
                                    className="delete-btn"
                                    title="Delete Camera"
                                >
                                    <Trash2 size={16} />
                                </button>
                            </td>
                        </tr>
                    ))
                ) : (
                    <tr>
                        <td colSpan="4" className="no-data">
                            No cameras found
                        </td>
                    </tr>
                )}
                </tbody>
            </table>

            {/* Pagination */}
            {filteredCameras.length > 0 && (
                <div className="pagination">
                    <button
                        onClick={prevPage}
                        disabled={currentPage === 1}
                        className="pagination-button"
                    >
                        <ChevronLeft size={16} />
                    </button>

                    {Array.from({ length: Math.ceil(filteredCameras.length / itemsPerPage) }).map((_, index) => (
                        <button
                            key={index}
                            onClick={() => paginate(index + 1)}
                            className={`pagination-button ${currentPage === index + 1 ? 'active' : ''}`}
                        >
                            {index + 1}
                        </button>
                    ))}

                    <button
                        onClick={nextPage}
                        disabled={currentPage === Math.ceil(filteredCameras.length / itemsPerPage)}
                        className="pagination-button"
                    >
                        <ChevronRight size={16} />
                    </button>
                </div>
            )}
        </div>
    );
}

export default CameraList;
