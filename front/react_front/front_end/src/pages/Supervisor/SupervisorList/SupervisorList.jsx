import React, { useState, useEffect } from 'react';
import { Edit, Trash2, User, Plus } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import {deleteSupervisor, getAllSupervisors} from '../../../service/supervisor_service/SupervisorService.js';
import './SupervisorList.css';
import {toast} from "react-toastify";

function SupervisorList() {
  const navigate = useNavigate();
  const [supervisors, setSupervisors] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');

  useEffect(() => {
    const fetchData = async () => {
      try {
        const data = await getAllSupervisors();
        setSupervisors(data);
      } catch (error) {
        console.error('Error fetching supervisors:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  const handleDelete = async (id) => {
    if (window.confirm('Are you sure you want to delete this supervisor?')) {
      try {
        // Call the delete API
        await deleteSupervisor(id);

        // Filter out the deleted supervisor from the list and update the state
        const updatedSupervisors = supervisors.filter(supervisor => supervisor.id !== id);
        setSupervisors(updatedSupervisors);

        // Show success toast
        toast.success('Supervisor deleted successfully');
      } catch (error) {
        console.error('Error deleting supervisor:', error);

        // Show error toast
        toast.error(error.message || 'Failed to delete supervisor');
      }
    }
  };

  const filteredSupervisors = supervisors.filter(supervisor =>
      (supervisor.fullName?.toString().toLowerCase().includes(searchTerm.toLowerCase()) || '') ||
      (supervisor.email?.toString().toLowerCase().includes(searchTerm.toLowerCase()) || '') ||
      (supervisor.cin?.toString().toLowerCase().includes(searchTerm.toLowerCase()) || '')
  );


  if (loading) {
    return (
        <div className="loading-container">
          <div className="loading">Loading supervisors...</div>
        </div>
    );
  }

  return (
      <div className="supervisor-container">
        <div className="supervisor-header">
          <h2>
            <User size={24} className="icon" />
            Supervisors Management
          </h2>
          <button
              onClick={() => navigate('/AddSupervisor')}
              className="add-button"
          >
            <Plus size={18} className="button-icon" />
            Add Supervisor
          </button>
        </div>

        <div className="search-bar">
          <input
              type="text"
              placeholder="Search supervisors..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
          />
        </div>

        <div className="table-container">
          <table className="supervisor-table">
            <thead>
            <tr>
              <th>Name</th>
              <th>Email</th>
              <th>CIN</th>
              <th>Phone</th>
              <th>Actions</th>
            </tr>
            </thead>
            <tbody>
            {filteredSupervisors.length > 0 ? (
                filteredSupervisors.map((supervisor) => (
                    <tr key={supervisor.id}>
                      <td>{supervisor.fullName}</td>
                      <td>{supervisor.email}</td>
                      <td>{supervisor.cin}</td>
                      <td>{supervisor.phoneNumber}</td>
                      <td className="actions">
                        <button
                            onClick={() => navigate('/UpdateSupervisor', { state: { supervisor } })}
                            className="edit-btn"
                        >
                          <Edit size={16} />
                        </button>
                        <button
                            onClick={() => handleDelete(supervisor.id)}
                            className="delete-btn"
                        >
                          <Trash2 size={16} />
                        </button>
                      </td>
                    </tr>
                ))
            ) : (
                <tr>
                  <td colSpan="5" className="no-data">
                    No supervisors found
                  </td>
                </tr>
            )}
            </tbody>
          </table>
        </div>
      </div>
  );
}

export default SupervisorList;
