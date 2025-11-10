import { getEmailFromToken } from '../auth_service/AuthService.js';


//const API_URL = window.location.hostname === "localhost" ? "http://localhost:8006" : "http://192.168.1.16:8006";

const API_URL = import.meta.env.VITE_API_GATEWAY_USER_MANAGEMENT;



export const CreateCamera = async (url, referance, model, activated, sector_id) => {

    const actorEmail = getEmailFromToken();
    if (!actorEmail) throw new Error("User email not found in token");


    const response = await fetch(`${API_URL}/camera/create`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            url: url,
            referance: referance,
            model: model,
            sector_id: sector_id,
            actor:actorEmail,
        }),
    });

    if (response.status !== 201) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to create camera');
    }
};





export const getCameraById = async (id) => {
    const response = await fetch(`${API_URL}/camera/${id}`, {
        method: 'GET',
        headers: {
            'Content-Type': 'application/json',
        },
    });

    if (response.status === 404) {
        return [];
    }

    if (response.status !== 200) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to get camera');
    }

    return await response.json();
};





export const getAllCameras = async () => {
    const response = await fetch(`${API_URL}/camera/get_all`);

    if (response.status === 404) {
        return [];
    }

    if (response.status !== 200) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to get cameras');
    }

    return await response.json();
};





export const updateCamera = async (id, url, referance, model, sector_id) => {

    const actorEmail = getEmailFromToken();
    if (!actorEmail) throw new Error("User email not found in token");


    const requestBody = {
        url: url,
        referance: referance,
        model: model,
        sector_id: sector_id,
        actor:actorEmail,
    };

    const response = await fetch(`${API_URL}/camera/update/${id}`, {
        method: 'PUT',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(requestBody),
    });

    if (response.status !== 200) {
        const errorData = await response.json();
        console.error('Backend error response:', errorData);
        throw new Error(errorData.detail || 'Failed to update camera');
    }
};





export const deleteCamera = async (id) => {

    const actorEmail = getEmailFromToken();
    if (!actorEmail) throw new Error("User email not found in token");


    const response = await fetch(`${API_URL}/camera/delete/${id}/actor/${actorEmail}`, {
        method: 'DELETE',
        headers: {
            'Content-Type': 'application/json',
        },
    });

    if (response.status !== 200) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to delete camera');
    }
};



export const startCamera = async (camera_id) => {
    try {
        const response = await fetch(`http://127.0.0.1:8000/camera/${camera_id}/start`, {
            method: "GET",
            headers: {
                'Accept': 'application/json',
                'Content-Type': 'application/json',
            },
        });

        if (!response.ok) {
            if (response.status === 404) {
                throw new Error('Camera not found');
            } else {
                throw new Error('An error occurred while starting the camera');
            }
        }


        const data = await response.json();
        console.log('Camera started successfully:', data);
    } catch (error) {
        console.error('Error:', error.message);

    }
};
