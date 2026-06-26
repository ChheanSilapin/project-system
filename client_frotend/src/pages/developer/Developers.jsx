import { useState } from 'react';
import Box from '@mui/material/Box';
import Typography from '@mui/material/Typography';
import Button from '@mui/material/Button';
import Table from '@mui/material/Table';
import TableBody from '@mui/material/TableBody';
import TableCell from '@mui/material/TableCell';
import TableContainer from '@mui/material/TableContainer';
import TableHead from '@mui/material/TableHead';
import TableRow from '@mui/material/TableRow';
import Paper from '@mui/material/Paper';
import Chip from '@mui/material/Chip';
import CircularProgress from '@mui/material/CircularProgress';
import Alert from '@mui/material/Alert';
import TextField from '@mui/material/TextField';
import InputAdornment from '@mui/material/InputAdornment';
import IconButton from '@mui/material/IconButton';
import Tooltip from '@mui/material/Tooltip';
import TablePagination from '@mui/material/TablePagination';
import { Plus, Search, Edit, Trash2, FolderCheck } from 'lucide-react';
import { useDeveloperQuery } from '../../hooks/queries/useDeveloper';
import { useModal } from '../../hooks/useModal';
import { formatDate } from '../../utils/helper';
import AddDeveloperModal from './AddModal';
import DeleteDeveloperModal from './DeleteModal';
import EditDeveloperModal from './EditModal';

export default function Developers() {
  const { data: developers = [], isLoading, error, refetch } = useDeveloperQuery();
  const { open: addOpen, handleOpen: openAdd, handleClose: closeAdd } = useModal();
  const { open: deleteOpen, handleOpen: openDelete, handleClose: closeDelete } = useModal();
  const { open: editOpen, handleOpen: openEdit, handleClose: closeEdit } = useModal();
  const [developerToDelete, setDeveloperToDelete] = useState(null);
  const [developerToEdit, setDeveloperToEdit] = useState(null);
  const [search, setSearch] = useState('');
  const [page, setPage] = useState(0);
  const [rowsPerPage, setRowsPerPage] = useState(10);

  const filtered = developers.filter((dev) => {
    const q = search.toLowerCase();
    return (
      dev.name.toLowerCase().includes(q) ||
      dev.position.toLowerCase().includes(q)
    );
  });

  const paginated = filtered.slice(
    page * rowsPerPage,
    page * rowsPerPage + rowsPerPage,
  );



  if (isLoading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', py: 12 }}>
        <CircularProgress size={32} />
      </Box>
    );
  }
  if (error) {
    return (
      <Alert
        severity="error"
        action={
          <Button color="inherit" size="small" onClick={() => refetch()}>
            Retry
          </Button>
        }
        sx={{ m: 2 }}
      >
        {error.message || 'Failed to load developers'}
      </Alert>
    );
  }

  /* ── Main ────────────────────────────────────────── */
  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', gap: 3 }}>
      {/* Header */}
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 2 }}>
        <Box>
          <Typography variant="h5" fontWeight={700}>
            Developers
          </Typography>
          <Typography variant="body2" color="text.secondary">
            {filtered.length} developer{filtered.length !== 1 ? 's' : ''} found
          </Typography>
        </Box>

        <Box sx={{ display: 'flex', gap: 1 }}>
          <Button variant="contained" size="small" startIcon={<Plus size={16} />} onClick={openAdd}>
            Add Developer
          </Button>
        </Box>
      </Box>

      {/* Search */}
      <TextField
        size="small"
        placeholder="Search by name or position…"
        value={search}
        onChange={(e) => {
          setSearch(e.target.value);
          setPage(0);
        }}
        slotProps={{
          input: {
            startAdornment: (
              <InputAdornment position="start">
                <Search size={16} />
              </InputAdornment>
            ),
          },
        }}
        sx={{ maxWidth: 360 }}
      />

      {/* Table */}
      <TableContainer component={Paper} variant="outlined">
        <Table size="small">
          <TableHead>
            <TableRow>
              <TableCell sx={{ fontWeight: 600 }}>Name</TableCell>
              <TableCell sx={{ fontWeight: 600 }}>Position</TableCell>
              <TableCell sx={{ fontWeight: 600 }}>Description</TableCell>
              <TableCell sx={{ fontWeight: 600 }}>Component Assignments</TableCell>
              <TableCell sx={{ fontWeight: 600 }}>Created</TableCell>
              <TableCell sx={{ fontWeight: 600 }} align="right">Actions</TableCell>
            </TableRow>
          </TableHead>

          <TableBody>
            {paginated.length === 0 ? (
              <TableRow>
                <TableCell colSpan={6} align="center" sx={{ py: 6 }}>
                  <Typography color="text.secondary" variant="body2">
                    {search ? 'No developers match your search.' : 'No developers yet.'}
                  </Typography>
                </TableCell>
              </TableRow>
            ) : (
              paginated.map((dev) => (
                <TableRow key={dev.id} hover>
                  <TableCell>
                    <Typography variant="body2" fontWeight={500}>
                      {dev.name}
                    </Typography>
                  </TableCell>

                  <TableCell>
                    <Typography variant="body2">{dev.position}</Typography>
                  </TableCell>

                  <TableCell>
                    <Typography variant="body2" color="text.secondary" sx={{ maxWidth: 240, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                      {dev.description || '—'}
                    </Typography>
                  </TableCell>

                  <TableCell>
                    <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
                      {dev.component_assignments?.length > 0 ? (
                        dev.component_assignments.map((ca) => (
                          <Chip
                            key={`${ca.project_id}-${ca.component_id}`}
                            label={`${ca.component_key} (${ca.project_name})`}
                            size="small"
                            variant="outlined"
                            color='primary'
                            icon={<FolderCheck size={12} />}
                          />
                        ))
                      ) : (
                        <Typography variant="body2" color="text.secondary">—</Typography>
                      )}
                    </Box>
                  </TableCell>

                  <TableCell>
                    <Typography variant="body2" color="text.secondary">
                      {formatDate(dev.created_at)}
                    </Typography>
                  </TableCell>

                  <TableCell align="right">
                    <Box sx={{ display: 'flex', justifyContent: 'flex-end', gap: 0.5 }}>
                      <Tooltip title="Edit">
                        <IconButton
                          size="small"
                          onClick={() => {
                            setDeveloperToEdit(dev);
                            openEdit();
                          }}
                        >
                          <Edit size={16} />
                        </IconButton>
                      </Tooltip>
                      <Tooltip title="Delete">
                        <IconButton
                          size="small"
                          color="error"
                          onClick={() => {
                            setDeveloperToDelete(dev);
                            openDelete();
                          }}
                        >
                          <Trash2 size={16} />
                        </IconButton>
                      </Tooltip>
                    </Box>
                  </TableCell>
                </TableRow>
              ))
            )}
          </TableBody>
        </Table>

        {filtered.length > rowsPerPage && (
          <TablePagination
            component="div"
            count={filtered.length}
            page={page}
            onPageChange={(_, p) => setPage(p)}
            rowsPerPage={rowsPerPage}
            onRowsPerPageChange={(e) => {
              setRowsPerPage(parseInt(e.target.value, 10));
              setPage(0);
            }}
            rowsPerPageOptions={[5, 10, 25]}
          />
        )}
      </TableContainer>

      <AddDeveloperModal open={addOpen} onClose={closeAdd} />
      <DeleteDeveloperModal open={deleteOpen} onClose={closeDelete} developer={developerToDelete} />
      <EditDeveloperModal open={editOpen} onClose={closeEdit} developer={developerToEdit} />
    </Box>
  );
}