import { getEmailFromToken } from '../auth_service/AuthService.js';


//const API_URL = window.location.hostname === "localhost" ? "http://localhost:8006" : "http://192.168.1.16:8006";

const API_URL = import.meta.env.VITE_API_GATEWAY_USER_MANAGEMENT;


export const createSector= async (name,description) => {


    const actorEmail = getEmailFromToken();
    if (!actorEmail) throw new Error("User email not found in token");



    const response = await fetch(`${API_URL}/sector/create`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            name: name,
            description: description,
            actor:actorEmail,
        })
    });

    if (response.status !== 201) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to create sector');
    }




};



export const getSectors = async () => {
    const response = await fetch(`${API_URL}/sector/get_all`);

    if(response.status ===404){
        return [];
    }
    else if (response.status !== 200) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to get all sectors');
    }
    return await response.json();
}



export const updateSector = async (id,name,description) => {

    const actorEmail = getEmailFromToken();
    if (!actorEmail) throw new Error("User email not found in token");


    const response = await fetch(`${API_URL}/sector/update/${id}`, {
        method: 'PUT',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
           name: name,
           description: description,
            actor:actorEmail,
        })
    });

    if (response.status !== 200) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to update sector');
    }


};



export const deleteSector = async (id)=>{

    const actorEmail = getEmailFromToken();
    if (!actorEmail) throw new Error("User email not found in token");


    const response = await fetch(`${API_URL}/sector/delete/${id}/actor/${actorEmail}`, {
        method: 'DELETE',
        headers: {
            'Content-Type': 'application/json',
        },
    });

    if (response.status !== 200) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to delete sector');
    }

}



export const getSectorsMap = async () => {
    const response = await fetch(`${API_URL}/sector/get_all`);

    if (!response.ok) {
        if (response.status === 404) return [];
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to get all sectors');
    }

    const sectors = await response.json();
    return sectors.map(({ id, name }) => ({ id, name }));
};
