import React, { useEffect, useState } from "react";
import { getAllLogs } from "../../service/LogService/LogService.js";
import "./LogPage.css";

function LogPage() {
    const [logs, setLogs] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [filterValue, setFilterValue] = useState("");
    const [sortField, setSortField] = useState("date");
    const [sortDirection, setSortDirection] = useState("desc");

    useEffect(() => {
        getAllLogs()
            .then((data) => {
                setLogs(data);
                setLoading(false);
            })
            .catch((err) => {
                setError(err.message);
                setLoading(false);
            });
    }, []);

    const handleFilterChange = (e) => {
        setFilterValue(e.target.value.toLowerCase());
    };

    const handleSort = (field) => {
        if (sortField === field) {
            setSortDirection(sortDirection === "asc" ? "desc" : "asc");
        } else {
            setSortField(field);
            setSortDirection("asc");
        }
    };

    const filteredLogs = logs.filter((log) => {
        return (
            log.target_type.toLowerCase().includes(filterValue) ||
            log.action.toLowerCase().includes(filterValue) ||
            log.target.toLowerCase().includes(filterValue) ||
            log.actor.toLowerCase().includes(filterValue)
        );
    });

    const sortedLogs = [...filteredLogs].sort((a, b) => {
        let comparison = 0;

        switch (sortField) {
            case "target_type":
                comparison = a.target_type.localeCompare(b.target_type);
                break;
            case "id":
                comparison = a.id - b.id;
                break;
            case "action":
                comparison = a.action.localeCompare(b.action);
                break;
            case "target":
                comparison = a.target.localeCompare(b.target);
                break;
            case "actor":
                comparison = a.actor.localeCompare(b.actor);
                break;
            case "date":
                comparison = new Date(a.date) - new Date(b.date);
                break;
            default:
                break;
        }

        return sortDirection === "asc" ? comparison : -comparison;
    });

    const renderSortIndicator = (field) => {
        if (sortField === field) {
            return sortDirection === "asc" ? " ▲" : " ▼";
        }
        return null;
    };

    if (loading) return <div id="log-loading">Loading logs...</div>;
    if (error) return <div id="log-error">Error: {error}</div>;

    return (
        <div id="log-container">
            <div id="log-header">
                <div id="log-controls">
                    <input
                        type="text"
                        id="log-filter"
                        placeholder="Filter logs..."
                        value={filterValue}
                        onChange={handleFilterChange}
                    />
                    <div id="log-count">{filteredLogs.length} entries</div>
                </div>
            </div>

            <div id="log-table-container">
                <table id="log-table">
                    <thead>
                    <tr>
                        <th onClick={() => handleSort("id")}>
                            ID {renderSortIndicator("id")}
                        </th>
                        <th onClick={() => handleSort("actor")}>
                            Actor {renderSortIndicator("actor")}
                        </th>
                        <th onClick={() => handleSort("action")}>
                            Action {renderSortIndicator("action")}
                        </th>
                        <th onClick={() => handleSort("target")}>
                            Target {renderSortIndicator("target")}
                        </th>
                        <th onClick={() => handleSort("target_type")}>
                            Target Type {renderSortIndicator("target_type")}
                        </th>
                        <th onClick={() => handleSort("date")}>
                            Date {renderSortIndicator("date")}
                        </th>
                    </tr>
                    </thead>

                    <tbody>
                    {sortedLogs.length > 0 ? (
                        sortedLogs.map((log) => (
                            <tr key={log.id}>
                                <td>{log.id}</td>
                                <td>{log.actor}</td>
                                <td>
                                        <span className={`action-badge ${log.action.toLowerCase()}`}>
                                            {log.action}
                                        </span>
                                </td>
                                <td>{log.target}</td>
                                <td>{log.target_type}</td>
                                <td>{new Date(log.date).toLocaleString()}</td>
                            </tr>
                        ))
                    ) : (
                        <tr>
                            <td colSpan="6" id="no-logs-message">
                                No logs found matching your filter.
                            </td>
                        </tr>
                    )}
                    </tbody>
                </table>
            </div>
        </div>
    );
}

export default LogPage;