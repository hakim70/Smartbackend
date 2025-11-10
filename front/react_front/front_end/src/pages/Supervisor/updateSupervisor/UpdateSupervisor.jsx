import React, { useState, useEffect } from 'react';
import { UserPen, Save, ArrowLeft } from 'lucide-react';
import { useNavigate, useLocation } from 'react-router-dom';
import { toast } from 'react-toastify';
import { updateSupervisor } from '../../../service/supervisor_service/SupervisorService.js';
import './UpdateSupervisor.css';

function UpdateSupervisor() {
  const navigate = useNavigate();
  const location = useLocation();
  const supervisor = location.state?.supervisor;

  const [formData, setFormData] = useState({
    email: '',
    cin: '',
    fullName: '',
    phoneNumber: '',
    password: '',
  });

  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (supervisor) {
      setFormData({
        email: supervisor.email || '',
        cin: supervisor.cin || '',
        fullName: supervisor.fullName || '',
        phoneNumber: supervisor.phoneNumber || '',
        password: '',
      });
    }
  }, [supervisor]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      await updateSupervisor(
          supervisor.id,
          formData.email,
          formData.cin,
          formData.fullName,
          formData.phoneNumber,
          formData.password || 'defaultpassword' // If no password entered, put default (or you can handle it better depending on your API)
      );

      toast.success('Supervisor updated successfully!');
      navigate('/supervisors');
    } catch (error) {
      console.error('Error updating supervisor:', error);
      toast.error(error.message || 'Failed to update supervisor');
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  if (!supervisor) {
    return (
        <div className="update-form-container">
          <h2>No supervisor selected</h2>
          <button
              onClick={() => navigate('/supervisors')}
              className="back-button"
          >
            <ArrowLeft size={18} className="button-icon" />
            Back to Supervisors
          </button>
        </div>
    );
  }

  return (
      <div className="update-form-container">
        <div className="supervisor-header">
          <h2>
            <UserPen size={24} className="icon" />
            Update Supervisor
          </h2>
          <button
              onClick={() => navigate('/supervisors')}
              className="back-button"
          >
            <ArrowLeft size={18} className="button-icon" />
            View All Supervisors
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
                    placeholder="Supervisor Name"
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
                    placeholder="supervisor@example.com"
                    required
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

                />
              </div>

              <div className="form-group">
                <label htmlFor="password">Password (leave empty if no change)</label>
                <input
                    type="password"
                    id="password"
                    name="password"
                    value={formData.password}
                    onChange={handleChange}
                    placeholder="••••••••"
                />
              </div>
            </div>

            <div className="form-actions">
              <button
                  type="submit"
                  className="submit-button"
                  disabled={loading}
              >
                {loading ? 'Processing...' : (
                    <>
                      <Save size={18} className="button-icon" />
                      Update Supervisor
                    </>
                )}
              </button>
            </div>
          </form>
        </div>
      </div>
  );
}

export default UpdateSupervisor;
