import React, { useState, useEffect } from 'react';
import useCollectionCenterStore from '../../stores/collectionCenterStore';
import collectionCentersAPI from '../../services/collectionCentersAPI';
import CenterForm from '../../components/admin/CenterForm';
import BulkImport from '../../components/admin/BulkImport';
import ConfirmDialog from '../../components/admin/ConfirmDialog';
import './CollectionCenterManagementPage.css';

const CollectionCenterManagementPage = () => {
  const { centers, fetchCenters, loading } = useCollectionCenterStore();
  const [searchTerm, setSearchTerm] = useState('');
  const [sortBy, setSortBy] = useState('name');
  const [showForm, setShowForm] = useState(false);
  const [showBulkImport, setShowBulkImport] = useState(false);
  const [editingCenter, setEditingCenter] = useState(null);
  const [deleteDialog, setDeleteDialog] = useState({ isOpen: false, center: null });
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchCenters();
  }, [fetchCenters]);

  const filteredCenters = centers
    .filter(c => 
      c.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      c.address.toLowerCase().includes(searchTerm.toLowerCase())
    )
    .sort((a, b) => {
      if (sortBy === 'name') return a.name.localeCompare(b.name);
      if (sortBy === 'capacity') return (b.capacity_kg || 0) - (a.capacity_kg || 0);
      return 0;
    });

  const handleCreate = async (data) => {
    try {
      await collectionCentersAPI.createCenter(data);
      await fetchCenters();
      setShowForm(false);
      setError(null);
    } catch (err) {
      setError(err.message);
    }
  };

  const handleUpdate = async (data) => {
    try {
      await collectionCentersAPI.updateCenter(editingCenter.id, data);
      await fetchCenters();
      setShowForm(false);
      setEditingCenter(null);
      setError(null);
    } catch (err) {
      setError(err.message);
    }
  };

  const handleDelete = async () => {
    try {
      await collectionCentersAPI.deleteCenter(deleteDialog.center.id);
      await fetchCenters();
      setDeleteDialog({ isOpen: false, center: null });
      setError(null);
    } catch (err) {
      setError(err.message);
    }
  };

  const handleBulkImport = async (file) => {
    try {
      await collectionCentersAPI.bulkImport(file);
      await fetchCenters();
      setShowBulkImport(false);
      setError(null);
    } catch (err) {
      throw new Error(err.message);
    }
  };

  const handleEdit = (center) => {
    setEditingCenter(center);
    setShowForm(true);
  };

  if (showForm) {
    return (
      <CenterForm
        center={editingCenter}
        onSubmit={editingCenter ? handleUpdate : handleCreate}
        onCancel={() => {
          setShowForm(false);
          setEditingCenter(null);
        }}
      />
    );
  }

  if (showBulkImport) {
    return (
      <BulkImport
        onImport={handleBulkImport}
        onCancel={() => setShowBulkImport(false)}
      />
    );
  }

  return (
    <div className="center-management-page">
      <div className="management-header">
        <h1>Collection Center Management</h1>
        <div className="header-actions">
          <button onClick={() => setShowBulkImport(true)} className="btn-bulk">
            Bulk Import
          </button>
          <button onClick={() => setShowForm(true)} className="btn-add">
            Add Center
          </button>
        </div>
      </div>

      {error && <div className="error-banner">{error}</div>}

      <div className="controls">
        <input
          type="text"
          placeholder="Search by name or address..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          className="search-input"
        />
        <select value={sortBy} onChange={(e) => setSortBy(e.target.value)} className="sort-select">
          <option value="name">Sort by Name</option>
          <option value="capacity">Sort by Capacity</option>
        </select>
      </div>

      {loading ? (
        <div className="loading">Loading centers...</div>
      ) : (
        <div className="centers-table">
          <table>
            <thead>
              <tr>
                <th>Name</th>
                <th>Address</th>
                <th>GPS</th>
                <th>Phone</th>
                <th>Capacity</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {filteredCenters.map(center => (
                <tr key={center.id}>
                  <td>{center.name}</td>
                  <td>{center.address}</td>
                  <td>{center.latitude}, {center.longitude}</td>
                  <td>{center.phone || '-'}</td>
                  <td>{center.capacity_kg ? `${center.capacity_kg} kg` : '-'}</td>
                  <td>
                    <span className={`status ${center.is_active ? 'active' : 'inactive'}`}>
                      {center.is_active ? 'Active' : 'Inactive'}
                    </span>
                  </td>
                  <td>
                    <button onClick={() => handleEdit(center)} className="btn-edit">
                      Edit
                    </button>
                    <button 
                      onClick={() => setDeleteDialog({ isOpen: true, center })} 
                      className="btn-delete"
                    >
                      Delete
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <ConfirmDialog
        isOpen={deleteDialog.isOpen}
        title="Delete Collection Center"
        message={`Are you sure you want to delete "${deleteDialog.center?.name}"?`}
        onConfirm={handleDelete}
        onCancel={() => setDeleteDialog({ isOpen: false, center: null })}
        confirmText="Delete"
        danger
      />
    </div>
  );
};

export default CollectionCenterManagementPage;
