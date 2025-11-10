import React, { useState } from 'react';
import { UserPlus, Save } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import './CreateSupervisor.css';
import { toast } from 'react-toastify';
import {CreateSupervisor} from "../../../service/supervisor_service/SupervisorService.js";



function AddSupervisor() {
  const navigate = useNavigate();
  const [formData, setFormData] = useState({
    email: '',
    cin: '',
    fullName: '',
    password: '',
    phoneNumber: '',
  });

  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      await CreateSupervisor(
          formData.email,
          formData.cin,
          formData.fullName,
          formData.phoneNumber,
          formData.password
      );

      toast.success('Supervisor added successfully!');  // success toast
      navigate('/supervisors');

    } catch (error) {
      console.error('Error adding supervisor:', error);
      toast.error(error.message || 'Failed to add supervisor');  // error toast
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  return (
    <div className="supervisor-container">
      <div className="supervisor-header">
        <h2>
          <UserPlus size={24} className="icon" />
          Add New Supervisor
        </h2>
        <button 
          onClick={() => navigate('/supervisors')} 
          className="back-button"
        >
          View All Supervisors
        </button>
      </div>

      <div className="form-container">
        <form onSubmit={handleSubmit}>
          <div className="form-grid">
            <div className="form-group">
              <label htmlFor="fullName">Full Name</label>
              <input
                type="text"
                id="fullName"
                name="fullName"
                value={formData.fullName}
                onChange={handleChange}
                placeholder="Name"
                required
              />
            </div>

            <div className="form-group">
              <label htmlFor="email">Email</label>
              <input
                type="email"
                id="email"
                name="email"
                value={formData.email}
                onChange={handleChange}
                placeholder="supervisor@example.com"
                required
              />
            </div>

            <div className="form-group">
              <label htmlFor="cin">CIN</label>
              <input
                type="text"
                id="cin"
                name="cin"
                value={formData.cin}
                onChange={handleChange}
                placeholder="National ID Number"
                required
              />
            </div>

            <div className="form-group">
              <label htmlFor="phoneNumber">Phone Number</label>
              <input
                type="tel"
                id="phoneNumber"
                name="phoneNumber"
                value={formData.phoneNumber}
                onChange={handleChange}
                placeholder="+1234567890"
                required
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
                required
              />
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
                  Register Supervisor
                </>
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}

export default AddSupervisor;