
//const API_URL = window.location.hostname === "localhost" ? "http://localhost:8008" : "http://192.168.1.16:8008";

const API_URL = import.meta.env.VITE_API_GATEWAY_LOGGER;


export const getAllLogs = async () => {
    const response = await fetch(`${API_URL}/log/getAll`);

    if (response.status === 404) {
        return [];
    }

    if (response.status !== 200) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to get logs');
    }

    return await response.json();
};
