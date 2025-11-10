// CameraForm.js
import React, { useState, useEffect } from "react";
import "./AddCamera.css"; // Ensure this CSS file exists and is renamed

// Component accepts mode ('add' or 'edit'), initial data for editing,
// a generic onSubmit handler, and onCancel
const AddCamera = ({ mode = 'add', initialData = null, onSubmit, onCancel }) => {
    // State for form fields
    const [url, setUrl] = useState("");
    const [referance, setreferance] = useState("");
    const [location, setLocation] = useState("");
    const [model, setModel] = useState("");

    // If initialData changes (e.g., when opening in edit mode), update form state
    useEffect(() => {
        if (initialData) {
            setUrl(initialData.url || "");
            setreferance(initialData.referance || "");
            setLocation(initialData.location || "");
            setModel(initialData.model || "");
        } else {
            // Clear form if no initial data (add mode or closing)
            setUrl("");
            setreferance("");
            setLocation("");
            setModel("");
        }
    }, [initialData]); // Rerun effect if initialData changes

    // Handle form submission via onSubmit prop
    const handleSubmitInternal = (event) => {
        event.preventDefault(); // Prevent default form submission
        if (!url.trim() || !location.trim() || !model.trim()) {
            alert("Please fill in all camera details (URL, Location, Model).");
            return;
        }
        // Pass the current form data to the parent's onSubmit handler
        onSubmit({
            url: url.trim(),
            referance: referance.trim(),
            sector_id: 1,
            model: model.trim(),
        });
    };

    // Dynamic title and button text based on mode
    const title = mode === 'edit' ? "Edit Camera" : "Add New Camera";
    const submitButtonText = mode === 'edit' ? "Save Changes" : "Add Camera";

    return (
        <div className="camera-form-overlay"> {/* Updated class name */}
            <div className="camera-form"> {/* Updated class name */}
                <form onSubmit={handleSubmitInternal}>
                    <h2>{title}</h2>
                    <input
                        type="text"
                        placeholder="Camera Stream URL"
                        value={url}
                        onChange={(e) => setUrl(e.target.value)}
                        className="camera-input"
                        required
                    />
                    <input
                        type="text"
                        placeholder="Camera referance"
                        value={referance}
                        onChange={(e) => setreferance(e.target.value)}
                        className="camera-input"
                        required
                    />
                    <input
                        type="text"
                        placeholder="Location"
                        value={location}
                        onChange={(e) => setLocation(e.target.value)}
                        className="camera-input"
                        required
                    />
                    <input
                        type="text"
                        placeholder="Camera Model"
                        value={model}
                        onChange={(e) => setModel(e.target.value)}
                        className="camera-input"
                        required
                    />
                    <div className="form-actions">
                        <button type="submit" className="submit-button"> {/* Updated class name */}
                            {submitButtonText}
                        </button>
                        <button type="button" onClick={onCancel} className="cancel-button">
                            Cancel
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
};

export default AddCamera;