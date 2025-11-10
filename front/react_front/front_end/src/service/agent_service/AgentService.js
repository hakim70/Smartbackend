

//const API_URL = window.location.hostname === "localhost" ? "http://localhost:8006" : "http://192.168.1.16:8006";

const API_URL = import.meta.env.VITE_API_GATEWAY_USER_MANAGEMENT;

export const CreateAgent = async (email, cin,sector_id,fullName,phoneNumber,password,) => {

    const actorEmail = getEmailFromToken();
    if (!actorEmail) throw new Error("User email not found in token");



    const response = await fetch(`${API_URL}/agent/create`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            email: email,
            cin: cin,
            sector_id: sector_id,
            fullName: fullName,
            phoneNumber: phoneNumber,
            password: password,
            actor:actorEmail,
        })
    });

    if (response.status !== 201) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to create agent');
    }




};


export const getAgentById = async (id) => {
    const response = await fetch(`${API_URL}/agent/${id}`,{
        method: 'GET',
        headers: {
            'Content-Type': 'application/json',
        },
    });

    if(response.status ===404){
        return [];
    }

    if (response.status !== 200) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to get agent');
    }
    return await response.json();



}


import { getEmailFromToken } from '../auth_service/AuthService.js';



export const getAllAgents = async () => {
    const response = await fetch(`${API_URL}/agent/get_all`);

    if(response.status ===404){
        return [];
    }
    else if (response.status !== 200) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to get agents');
    }
    return await response.json();
}



export const updateAgent = async (id, email, cin, sector_id, fullName, phoneNumber, password) => {


    const actorEmail = getEmailFromToken();
    if (!actorEmail) throw new Error("User email not found in token");



    const requestBody = {
        email: email,
        cin: cin,
        sector_id: sector_id,
        fullName: fullName,
        phoneNumber: phoneNumber,
        password: password || "",
        actor:actorEmail,

    };


    const response = await fetch(`${API_URL}/agent/update/${id}`, {
        method: 'PUT',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(requestBody),
    });

    if (response.status !== 200) {
        const errorData = await response.json();
        console.error('Backend error response:', errorData);
        throw new Error(errorData.detail || 'Failed to update agent');
    }
};





export const deleteAgent = async (id)=>{

    const actorEmail = getEmailFromToken();
    if (!actorEmail) throw new Error("User email not found in token");


    const response = await fetch(`${API_URL}/agent/delete/${id}/actor/${actorEmail}`, {
        method: 'DELETE',
        headers: {
            'Content-Type': 'application/json',
        },
    });

    if (response.status !== 200) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to delete agent');
    }

}




export const getNotActiveAgents = async () => {
    const response = await fetch(`${API_URL}/agent/get_not_active`);

    if(response.status ===404){
        return [];
    }
    else if (response.status !== 200) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to get not activated agents');
    }
    return await response.json();
}

export const activateAgent = async (id) => {
    try {
        const response = await fetch(`${API_URL}/agent/activate/${id}`, {
            method: 'PATCH',
            headers: {
                'Content-Type': 'application/json',
            },
        });

        if (!response.ok) {
            throw new Error(`Failed to activate agent: ${response.statusText}`);
        }


    } catch (error) {
        console.error('Error activating agent:', error);
        throw error;
    }
};
