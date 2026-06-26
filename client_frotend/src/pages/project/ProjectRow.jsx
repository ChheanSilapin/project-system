import { useState } from "react";
import { Edit, Trash2, ChevronDown, ChevronUp } from "lucide-react";
import { formatDate, getStatusColor } from "../../utils/helper";
import TableRow from "@mui/material/TableRow";
import TableCell from "@mui/material/TableCell";
import IconButton from "@mui/material/IconButton";
import Typography from "@mui/material/Typography";
import Chip from "@mui/material/Chip";
import Table from "@mui/material/Table";
import Box from "@mui/material/Box";
import Tooltip from "@mui/material/Tooltip";
import Collapse from "@mui/material/Collapse";
import TableHead from "@mui/material/TableHead";
import TableBody from "@mui/material/TableBody";

export default function ProjectRow({ project, onEdit, onDelete }) {
    const [open, setOpen] = useState(false);
    const hasComponents = project.components && project.components.length > 0;

    return (
        <>
            {/* Main row */}
            <TableRow hover sx={{ '& > *': { borderBottom: 'unset' } }}>
                <TableCell sx={{ width: 40 }}>
                    {hasComponents && (
                        <IconButton size="small" onClick={() => setOpen(!open)}>
                            {open ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
                        </IconButton>
                    )}
                </TableCell>
                <TableCell>
                    <Typography variant="body2" fontWeight={500}>
                        {project.project_name}
                    </Typography>
                </TableCell>
                <TableCell>
                    <Typography variant="body2" fontWeight={500} sx={{ maxWidth: 240, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                        {project.description}
                    </Typography>
                </TableCell>
                <TableCell>
                    <Typography variant="body2">{formatDate(project.start_at)}</Typography>
                </TableCell>
                <TableCell>
                    <Typography variant="body2">{formatDate(project.completed_at)}</Typography>
                </TableCell>
                <TableCell>
                    <Chip
                        label={project.status}
                        color={getStatusColor(project.status)}
                        size="small"
                        variant="filled"
                    />
                </TableCell>
                <TableCell>
                    <Typography variant="body2">{formatDate(project.created_at)}</Typography>
                </TableCell>
                <TableCell align="right">
                    <Box sx={{ display: 'flex', justifyContent: 'flex-end', gap: 0.5 }}>
                        <Tooltip title="Edit">
                            <IconButton size="small" onClick={() => onEdit(project)}>
                                <Edit size={16} />
                            </IconButton>
                        </Tooltip>
                        <Tooltip title="Delete">
                            <IconButton size="small" color="error" onClick={() => onDelete(project)}>
                                <Trash2 size={16} />
                            </IconButton>
                        </Tooltip>
                    </Box>
                </TableCell>
            </TableRow>

            {/* Collapsible components row */}
            {hasComponents && (
                <TableRow>
                    <TableCell sx={{ py: 0 }} colSpan={8}>
                        <Collapse in={open} timeout="auto" unmountOnExit>
                            <Box sx={{ py: 1.5, px: 2 }}>
                                <Typography variant="subtitle2" sx={{ mb: 1 }}>
                                    Components
                                </Typography>
                                <Table size="small">
                                    <TableHead>
                                        <TableRow>
                                            <TableCell sx={{ fontWeight: 600 }}>Component Name</TableCell>
                                            <TableCell sx={{ fontWeight: 600 }}>Git URL</TableCell>
                                            <TableCell sx={{ fontWeight: 600 }}>Domain Name</TableCell>
                                            <TableCell sx={{ fontWeight: 600 }}>Server URL</TableCell>
                                            <TableCell align="right" sx={{ fontWeight: 600 }}>Actions</TableCell>
                                        </TableRow>
                                    </TableHead>
                                    <TableBody>
                                        {project.components.map((comp) => (
                                            <TableRow key={comp.id}>
                                                <TableCell>{comp.key}</TableCell>
                                                <TableCell>
                                                    <Typography
                                                        component="a"
                                                        href={comp.repo_url}
                                                        target="_blank"
                                                        rel="noopener noreferrer"
                                                        variant="body2"
                                                        color="primary"
                                                        sx={{ textDecoration: 'none', '&:hover': { textDecoration: 'underline' } }}
                                                    >
                                                        {comp.repo_url}
                                                    </Typography>
                                                </TableCell>
                                                <TableCell>
                                                    <Typography
                                                        component="a"
                                                        href={comp.app_url}
                                                        target="_blank"
                                                        rel="noopener noreferrer"
                                                        variant="body2"
                                                        color="primary"
                                                        sx={{ textDecoration: 'none', '&:hover': { textDecoration: 'underline' } }}
                                                    >
                                                        {comp.app_url}
                                                    </Typography>
                                                </TableCell>
                                                <TableCell>
                                                    <Typography
                                                        component="a"
                                                        href={comp.server_url}
                                                        target="_blank"
                                                        rel="noopener noreferrer"
                                                        variant="body2"
                                                        color="primary"
                                                        sx={{ textDecoration: 'none', '&:hover': { textDecoration: 'underline' } }}
                                                    >
                                                        {comp.server_url}
                                                    </Typography>
                                                </TableCell>
                                                <TableCell align="right">
                                                    <Box sx={{ display: 'flex', justifyContent: 'flex-end', gap: 0.5 }}>
                                                        <Tooltip title="Edit">
                                                            <IconButton size="small">
                                                                <Edit size={16} />
                                                            </IconButton>
                                                        </Tooltip>

                                                    </Box>
                                                </TableCell>
                                            </TableRow>
                                        ))}
                                    </TableBody>
                                </Table>
                            </Box>
                        </Collapse>
                    </TableCell>
                </TableRow>
            )}

        </>
    );
}