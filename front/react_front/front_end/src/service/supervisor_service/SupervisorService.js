import { getEmailFromToken } from '../auth_service/AuthService.js';


//const API_URL = window.location.hostname === "localhost" ? "http://localhost:8006" : "http://192.168.1.16:8006";

const API_URL = import.meta.env.VITE_API_GATEWAY_USER_MANAGEMENT;

export const CreateSupervisor = async (email, cin,fullName,phoneNumber,password,) => {


    const actorEmail = getEmailFromToken();
    if (!actorEmail) throw new Error("User email not found in token");


    const response = await fetch(`${API_URL}/supervisor/create`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            email: email,
            cin: cin,
            fullName: fullName,
            phoneNumber: phoneNumber,
            password: password,
            actor:actorEmail,
        })
    });

    if (response.status !== 201) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to create supervisor');
    }




};



export const getAllSupervisors = async () => {
    const response = await fetch(`${API_URL}/supervisor/get_all`);

    if(response.status ===404){
        return [];
    }
    else if (response.status !== 200) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to get all supervisors');
    }
    return await response.json();
}



export const updateSupervisor = async (id,email,cin,fullName,phoneNumber,password,) => {


    const actorEmail = getEmailFromToken();
    if (!actorEmail) throw new Error("User email not found in token");



    const response = await fetch(`${API_URL}/supervisor/update/${id}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                email: email,
                cin: cin,
                fullName: fullName,
                phoneNumber: phoneNumber,
                password: password,
                actor:actorEmail,
            })
        });

        if (response.status !== 200) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Failed to update supervisor');
        }


};



export const deleteSupervisor = async (id)=>{


    const actorEmail = getEmailFromToken();
    if (!actorEmail) throw new Error("User email not found in token");



     const response = await fetch(`${API_URL}/supervisor/delete/${id}/actor/${actorEmail}`, {
         method: 'DELETE',
         headers: {
             'Content-Type': 'application/json',
         },
     });

    if (response.status !== 200) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to delete supervisor');
    }

}