import Alert from "@mui/material/Alert";
import Box from "@mui/material/Box";
import Typography from "@mui/material/Typography";
import Button from "@mui/material/Button";
import { useClientQuery } from "../../hooks/queries/useClient";
import CircularProgress from "@mui/material/CircularProgress";
import { Edit, Plus, Search, Trash2 } from "lucide-react";
import TextField from "@mui/material/TextField";
import InputAdornment from "@mui/material/InputAdornment";
import Paper from "@mui/material/Paper";
import { formatDate } from "../../utils/helper";
import TableContainer from "@mui/material/TableContainer";
import TableHead from "@mui/material/TableHead";
import TableRow from "@mui/material/TableRow";
import TableCell from "@mui/material/TableCell";
import TableBody from "@mui/material/TableBody";
import IconButton from "@mui/material/IconButton";
import Tooltip from "@mui/material/Tooltip";
import Table from "@mui/material/Table";
import Chip from "@mui/material/Chip";
import { useModal } from "../../hooks/useModal";
import AddClientModal from "./AddModal";
import EditModal from "./EditModal";
import { useState } from "react";

export default function Clients() {
  const { data: clients = [], isLoading, error, refetch } = useClientQuery();
  const { open: addOpen, handleOpen: openAdd, handleClose: closeAdd } = useModal();
  const { open: editOpen, handleOpen: openEdit, handleClose: closeEdit } = useModal();
  const [clientToEdit, setClientToEdit] = useState(null);

  const handleEdit = (client) => {
    setClientToEdit(client);
    openEdit();
  };

  if (isLoading) {
    return (
      <Box
        sx={{
          display: "flex",
          justifyContent: "center",
          alignItems: "center",
          py: 12,
        }}
      >
        <CircularProgress size={32} />
      </Box>
    );
  }
  if (error) {
    return (
      <Alert severity="error"
        action={
          <Button color="inherit" size="small" onClick={() => refetch()}>
            Retry
          </Button>
        }
      >{error.message || 'Failed to load clients'}
      </Alert>
    );
  }
  return (
    <Box sx={{ display: "flex", flexDirection: "column", gap: 3 }}>
      {/* Header */}
      <Box
        sx={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          flexWrap: "wrap",
          gap: 2,
        }}
      >
        <Box>
          <Typography variant="h5" fontWeight={700}>
            Clients
          </Typography>
          <Typography variant="body2" color="text.secondary">
            {clients.length} client{clients.length !== 1 ? "s" : ""} found
          </Typography>
        </Box>
        <Box sx={{ display: 'flex', gap: 1 }}>
          <Button variant="contained" size="small" startIcon={<Plus size={16} />} onClick={openAdd}>
            Add Clients
          </Button>
        </Box>
      </Box>

      {/* Search */}
      <TextField
        size="small"
        placeholder="Search by name …"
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
      <TableContainer component={Paper} variant="outlined">
        <Table size="small">
          <TableHead>
            <TableRow>
              <TableCell sx={{ fontWeight: 600 }}>Client Name</TableCell>
              <TableCell sx={{ fontWeight: 600 }}>Email</TableCell>
              <TableCell sx={{ fontWeight: 600 }}>Phone</TableCell>
              <TableCell sx={{ fontWeight: 600 }}>Projects</TableCell>
              <TableCell sx={{ fontWeight: 600 }}>Created_At</TableCell>
              <TableCell sx={{ fontWeight: 600 }} align="right">Actions</TableCell>
            </TableRow>
          </TableHead>

          <TableBody>
            {clients.map((client) => (
              <TableRow key={client.id} hover>
                <TableCell>
                  <Typography variant="body2" fontWeight={500}>
                    {client.name}
                  </Typography>
                </TableCell>
                <TableCell>
                  <Typography variant="body2" fontWeight={500} sx={{ maxWidth: 240, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                    {client.email}
                  </Typography>
                </TableCell>
                <TableCell>
                  <Typography variant="body2" fontWeight={500}>
                    {client.phone}
                  </Typography>
                </TableCell>
                <TableCell>
                  <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
                    {client.project_names?.length > 0 ? (
                      client.project_names.map((projectName, index) => (
                        <Chip key={index} label={projectName} size="small" />
                      ))
                    ) : (
                      <Typography variant="body2" color="text.secondary">
                        No projects
                      </Typography>
                    )}
                  </Box>
                </TableCell>
                <TableCell>
                  <Typography variant="body2" fontWeight={500}>
                    {formatDate(client.created_at)}
                  </Typography>
                </TableCell>

                <TableCell align="right">
                  <Box sx={{ display: 'flex', justifyContent: 'flex-end', gap: 0.5 }}>
                    <Tooltip title="Edit">
                      <IconButton size="small" onClick={() => handleEdit(client)}>
                        <Edit size={16} />
                      </IconButton>
                    </Tooltip>
                    <Tooltip title="Delete">
                      <IconButton size="small" color="error">
                        <Trash2 size={16} />
                      </IconButton>
                    </Tooltip>
                  </Box>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>


      </TableContainer>

      <AddClientModal open={addOpen} onClose={closeAdd} />
      <EditModal open={editOpen} onClose={closeEdit} client={clientToEdit} />
    </Box>
  );
}
