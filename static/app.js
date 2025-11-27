// Configuración de la API
const API_BASE_URL = 'http://localhost:8000';

// Estado global de la aplicación
let tareas = [];
let tareaEditando = null;
let filtroPrioridad = '';
let busquedaTexto = '';

// Inicialización
document.addEventListener('DOMContentLoaded', () => {
    try {
        inicializarEventos();
        cargarTareas();
    } catch (error) {
        console.error('Error al inicializar la aplicación:', error);
        mostrarToast('error', 'Error al inicializar la aplicación');
    }
});

// Inicializar event listeners
function inicializarEventos() {
    // Botones del header
    document.getElementById('btnNuevaTarea').addEventListener('click', () => abrirModalNuevaTarea());
    document.getElementById('btnRefrescar').addEventListener('click', () => {
        cargarTareas();
        cargarEstadisticas();
    });

    // Filtros
    document.getElementById('filtroPrioridad').addEventListener('change', (e) => {
        filtroPrioridad = e.target.value;
        renderizarTareas();
    });

    document.getElementById('buscarTarea').addEventListener('input', (e) => {
        busquedaTexto = e.target.value.toLowerCase();
        renderizarTareas();
    });

    // Estadísticas
    document.getElementById('btnEstadisticas').addEventListener('click', () => {
        const panel = document.getElementById('panelEstadisticas');
        if (panel.style.display === 'none') {
            panel.style.display = 'block';
            cargarEstadisticas();
        } else {
            panel.style.display = 'none';
        }
    });

    document.getElementById('btnCerrarStats').addEventListener('click', () => {
        document.getElementById('panelEstadisticas').style.display = 'none';
    });

    // Modal
    document.getElementById('btnCerrarModal').addEventListener('click', cerrarModal);
    document.getElementById('btnCancelar').addEventListener('click', cerrarModal);
    document.getElementById('formTarea').addEventListener('submit', guardarTarea);

    // Cerrar modal al hacer clic fuera
    document.getElementById('modalTarea').addEventListener('click', (e) => {
        if (e.target.id === 'modalTarea') {
            cerrarModal();
        }
    });
}

// ==================== API Calls ====================

async function fetchAPI(endpoint, options = {}) {
    const url = `${API_BASE_URL}${endpoint}`;
    const config = {
        headers: {
            'Content-Type': 'application/json',
        },
        ...options,
    };

    if (options.body) {
        config.body = JSON.stringify(options.body);
    }

    try {
        mostrarLoading(true);
        const response = await fetch(url, config);
        
        // Manejar respuestas vacías (como DELETE 204)
        if (response.status === 204) {
            mostrarLoading(false);
            return null;
        }

        // Intentar parsear JSON solo si hay contenido
        let data = null;
        const contentType = response.headers.get('content-type');
        if (contentType && contentType.includes('application/json')) {
            try {
                data = await response.json();
            } catch (jsonError) {
                console.error('Error al parsear JSON:', jsonError);
                throw new Error('Respuesta inválida del servidor');
            }
        }

        if (!response.ok) {
            const errorMsg = data?.detail || data?.error || `Error ${response.status}: ${response.statusText}`;
            throw new Error(errorMsg);
        }

        return data;
    } catch (error) {
        console.error('Error en API:', error);
        const errorMessage = error.message || 'Error al conectar con el servidor';
        mostrarToast('error', errorMessage);
        throw error;
    } finally {
        mostrarLoading(false);
    }
}

async function cargarTareas() {
    try {
        const data = await fetchAPI('/tareas?limit=1000');
        tareas = Array.isArray(data) ? data : [];
        renderizarTareas();
        if (tareas.length > 0) {
            mostrarToast('success', `${tareas.length} tareas cargadas`);
        }
    } catch (error) {
        console.error('Error al cargar tareas:', error);
        // Asegurar que las tareas estén vacías si hay error
        tareas = [];
        renderizarTareas();
    }
}

async function cargarEstadisticas() {
    try {
        const stats = await fetchAPI('/estadisticas');
        if (stats) {
            mostrarEstadisticas(stats);
        }
    } catch (error) {
        console.error('Error al cargar estadísticas:', error);
        mostrarToast('error', 'Error al cargar las estadísticas');
    }
}

async function crearTarea(tareaData) {
    return await fetchAPI('/tareas', {
        method: 'POST',
        body: tareaData,
    });
}

async function actualizarTarea(id, tareaData) {
    return await fetchAPI(`/tareas/${id}`, {
        method: 'PUT',
        body: tareaData,
    });
}

async function eliminarTarea(id) {
    const result = await fetchAPI(`/tareas/${id}`, {
        method: 'DELETE',
    });
    return result; // Puede ser null para DELETE 204
}

// ==================== Renderizado ====================

function renderizarTareas() {
    try {
        // Filtrar tareas
        let tareasFiltradas = tareas || [];

        if (filtroPrioridad) {
            tareasFiltradas = tareasFiltradas.filter(t => t.prioridad === filtroPrioridad);
        }

        if (busquedaTexto) {
            tareasFiltradas = tareasFiltradas.filter(t =>
                (t.titulo && t.titulo.toLowerCase().includes(busquedaTexto)) ||
                (t.descripcion && t.descripcion.toLowerCase().includes(busquedaTexto))
            );
        }

        // Limpiar columnas
        const estados = ['PENDIENTE', 'EN_PROGRESO', 'COMPLETADA', 'CANCELADA'];
        estados.forEach(estado => {
            const column = document.getElementById(`column-${estado}`);
            if (column) {
                column.innerHTML = '';
                
                // Mostrar mensaje si no hay tareas
                if (tareasFiltradas.filter(t => t.estado === estado).length === 0) {
                    const emptyState = document.createElement('div');
                    emptyState.className = 'empty-state';
                    emptyState.innerHTML = '<i class="fas fa-inbox"></i><p>No hay tareas</p>';
                    column.appendChild(emptyState);
                }
            }
        });

        // Renderizar tareas
        tareasFiltradas.forEach(tarea => {
            if (!tarea || !tarea.estado) return;
            const column = document.getElementById(`column-${tarea.estado}`);
            if (column) {
                // Remover empty state si existe
                const emptyState = column.querySelector('.empty-state');
                if (emptyState) {
                    emptyState.remove();
                }
                column.appendChild(crearTarjetaTarea(tarea));
            }
        });

        // Actualizar contadores
        estados.forEach(estado => {
            const countElement = document.getElementById(`count-${estado}`);
            if (countElement) {
                const count = tareasFiltradas.filter(t => t.estado === estado).length;
                countElement.textContent = count;
            }
        });
    } catch (error) {
        console.error('Error al renderizar tareas:', error);
        mostrarToast('error', 'Error al mostrar las tareas');
    }
}

function crearTarjetaTarea(tarea) {
    if (!tarea || !tarea.id) {
        console.error('Tarea inválida:', tarea);
        return document.createDocumentFragment();
    }

    const card = document.createElement('div');
    card.className = 'task-card';
    card.draggable = true;
    card.dataset.tareaId = tarea.id;
    card.dataset.estado = tarea.estado || 'PENDIENTE';

    // Eventos de drag & drop
    card.addEventListener('dragstart', (e) => {
        e.dataTransfer.setData('text/plain', tarea.id.toString());
        card.classList.add('dragging');
    });

    card.addEventListener('dragend', () => {
        card.classList.remove('dragging');
    });

    const titulo = escapeHtml(tarea.titulo || 'Sin título');
    const descripcion = tarea.descripcion ? `<div class="task-description">${escapeHtml(tarea.descripcion)}</div>` : '';
    const prioridad = tarea.prioridad || 'MEDIA';
    const fecha = tarea.fecha_creacion ? formatearFecha(tarea.fecha_creacion) : '';

    card.innerHTML = `
        <div class="task-card-header">
            <div class="task-title">${titulo}</div>
            <div class="task-actions">
                <button onclick="editarTarea(${tarea.id})" title="Editar">
                    <i class="fas fa-edit"></i>
                </button>
                <button class="btn-delete" onclick="confirmarEliminar(${tarea.id})" title="Eliminar">
                    <i class="fas fa-trash"></i>
                </button>
            </div>
        </div>
        ${descripcion}
        <div class="task-meta">
            <span class="priority-badge priority-${prioridad}">${prioridad}</span>
            ${fecha ? `<small style="color: var(--text-light);">${fecha}</small>` : ''}
        </div>
    `;

    return card;
}

// ==================== Drag & Drop ====================

function allowDrop(ev) {
    ev.preventDefault();
}

function drop(ev) {
    ev.preventDefault();
    const tareaId = parseInt(ev.dataTransfer.getData('text/plain'));
    const nuevoEstado = ev.currentTarget.closest('.kanban-column').dataset.estado;
    const tarea = tareas.find(t => t.id === tareaId);

    if (tarea && tarea.estado !== nuevoEstado) {
        cambiarEstadoTarea(tareaId, nuevoEstado);
    }
}

async function cambiarEstadoTarea(id, nuevoEstado) {
    try {
        const tarea = tareas.find(t => t.id === id);
        if (!tarea) return;

        await actualizarTarea(id, { estado: nuevoEstado });
        
        // Actualizar en el estado local
        tarea.estado = nuevoEstado;
        renderizarTareas();
        mostrarToast('success', 'Estado actualizado correctamente');
        // Actualizar estadísticas si el panel está visible
        const panelStats = document.getElementById('panelEstadisticas');
        if (panelStats && panelStats.style.display !== 'none') {
            cargarEstadisticas();
        }
    } catch (error) {
        mostrarToast('error', 'No se pudo cambiar el estado. Verifica las reglas de transición.');
        cargarTareas(); // Recargar para sincronizar
    }
}

// ==================== Modal ====================

function abrirModalNuevaTarea() {
    tareaEditando = null;
    document.getElementById('modalTitulo').textContent = 'Nueva Tarea';
    document.getElementById('formTarea').reset();
    document.getElementById('tareaId').value = '';
    document.getElementById('estado').value = 'PENDIENTE';
    document.getElementById('prioridad').value = 'MEDIA';
    document.getElementById('modalTarea').classList.add('show');
}

function editarTarea(id) {
    const tarea = tareas.find(t => t.id === id);
    if (!tarea) return;

    tareaEditando = tarea;
    document.getElementById('modalTitulo').textContent = 'Editar Tarea';
    document.getElementById('tareaId').value = tarea.id;
    document.getElementById('titulo').value = tarea.titulo;
    document.getElementById('descripcion').value = tarea.descripcion || '';
    document.getElementById('estado').value = tarea.estado;
    document.getElementById('prioridad').value = tarea.prioridad;
    document.getElementById('modalTarea').classList.add('show');
}

function cerrarModal() {
    document.getElementById('modalTarea').classList.remove('show');
    tareaEditando = null;
}

async function guardarTarea(e) {
    e.preventDefault();

    const formData = {
        titulo: document.getElementById('titulo').value.trim(),
        descripcion: document.getElementById('descripcion').value.trim() || null,
        estado: document.getElementById('estado').value,
        prioridad: document.getElementById('prioridad').value,
    };

    try {
        if (tareaEditando) {
            // Actualizar
            const tareaActualizada = await actualizarTarea(tareaEditando.id, formData);
            const index = tareas.findIndex(t => t.id === tareaActualizada.id);
            if (index !== -1) {
                tareas[index] = tareaActualizada;
            }
            mostrarToast('success', 'Tarea actualizada correctamente');
        } else {
            // Crear
            const nuevaTarea = await crearTarea(formData);
            tareas.push(nuevaTarea);
            mostrarToast('success', 'Tarea creada correctamente');
        }

        cerrarModal();
        renderizarTareas();
        // Actualizar estadísticas si el panel está visible
        const panelStats = document.getElementById('panelEstadisticas');
        if (panelStats && panelStats.style.display !== 'none') {
            cargarEstadisticas();
        }
    } catch (error) {
        console.error('Error al guardar tarea:', error);
    }
}

// ==================== Eliminar ====================

async function confirmarEliminar(id) {
    const tarea = tareas.find(t => t.id === id);
    if (!tarea) return;

    if (confirm(`¿Estás seguro de eliminar la tarea "${tarea.titulo}"?`)) {
        try {
            await eliminarTarea(id);
            tareas = tareas.filter(t => t.id !== id);
            renderizarTareas();
            mostrarToast('success', 'Tarea eliminada correctamente');
            // Actualizar estadísticas si el panel está visible
            const panelStats = document.getElementById('panelEstadisticas');
            if (panelStats && panelStats.style.display !== 'none') {
                cargarEstadisticas();
            }
        } catch (error) {
            console.error('Error al eliminar tarea:', error);
            // Recargar tareas para sincronizar
            cargarTareas();
        }
    }
}

// ==================== Utilidades ====================

function mostrarLoading(mostrar) {
    const overlay = document.getElementById('loadingOverlay');
    if (mostrar) {
        overlay.classList.add('show');
    } else {
        overlay.classList.remove('show');
    }
}

function mostrarToast(tipo, mensaje) {
    const container = document.getElementById('toastContainer');
    const toast = document.createElement('div');
    toast.className = `toast ${tipo}`;

    const icon = tipo === 'success' ? 'fa-check-circle' : 
                 tipo === 'error' ? 'fa-exclamation-circle' : 
                 'fa-info-circle';

    toast.innerHTML = `
        <i class="fas ${icon}"></i>
        <span>${escapeHtml(mensaje)}</span>
    `;

    container.appendChild(toast);

    // Auto-remover después de 3 segundos
    setTimeout(() => {
        toast.style.animation = 'slideInRight 0.3s reverse';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function formatearFecha(fechaString) {
    const fecha = new Date(fechaString);
    const ahora = new Date();
    const diffMs = ahora - fecha;
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMs / 3600000);
    const diffDays = Math.floor(diffMs / 86400000);

    if (diffMins < 1) return 'Ahora';
    if (diffMins < 60) return `Hace ${diffMins} min`;
    if (diffHours < 24) return `Hace ${diffHours} h`;
    if (diffDays < 7) return `Hace ${diffDays} días`;
    
    return fecha.toLocaleDateString('es-ES', {
        day: 'numeric',
        month: 'short',
        year: fecha.getFullYear() !== ahora.getFullYear() ? 'numeric' : undefined
    });
}

// ==================== Estadísticas ====================

function mostrarEstadisticas(stats) {
    // Métricas principales
    document.getElementById('stat-total').textContent = stats.total_tareas || 0;
    document.getElementById('stat-wip').textContent = stats.wip || 0;
    document.getElementById('stat-tasa-completado').textContent = `${stats.tasa_completado || 0}%`;
    document.getElementById('stat-tasa-cancelacion').textContent = `${stats.tasa_cancelacion || 0}%`;

    // Throughput
    const throughput = stats.throughput || {};
    document.getElementById('stat-throughput-hoy').textContent = throughput.hoy || 0;
    document.getElementById('stat-throughput-semana').textContent = throughput.semana || 0;
    document.getElementById('stat-throughput-mes').textContent = throughput.mes || 0;

    // Tiempos
    const leadTime = stats.lead_time_promedio;
    const cycleTime = stats.cycle_time_promedio;
    document.getElementById('stat-lead-time').textContent = leadTime !== null && leadTime !== undefined ? leadTime : '-';
    document.getElementById('stat-cycle-time').textContent = cycleTime !== null && cycleTime !== undefined ? cycleTime : '-';

    // Gráfico de estados
    mostrarGraficoEstados(stats.tareas_por_estado || {}, stats.total_tareas || 1);
    
    // Gráfico de prioridades
    mostrarGraficoPrioridades(stats.tareas_por_prioridad || {}, stats.total_tareas || 1);
}

function mostrarGraficoEstados(porEstado, total) {
    const container = document.getElementById('chart-estados');
    container.innerHTML = '';

    const estados = {
        'PENDIENTE': { label: 'Pendiente', color: '#6b7280' },
        'EN_PROGRESO': { label: 'En Progreso', color: '#f59e0b' },
        'COMPLETADA': { label: 'Completada', color: '#10b981' },
        'CANCELADA': { label: 'Cancelada', color: '#ef4444' }
    };

    Object.entries(estados).forEach(([estado, info]) => {
        const count = porEstado[estado] || 0;
        const porcentaje = total > 0 ? (count / total * 100).toFixed(1) : 0;

        const item = document.createElement('div');
        item.className = 'chart-item';
        item.innerHTML = `
            <div>
                <div class="chart-item-label">${info.label}</div>
                <div class="chart-bar">
                    <div class="chart-bar-fill" style="width: ${porcentaje}%; background: ${info.color};"></div>
                </div>
            </div>
            <div class="chart-item-value">${count}</div>
        `;
        container.appendChild(item);
    });
}

function mostrarGraficoPrioridades(porPrioridad, total) {
    const container = document.getElementById('chart-prioridades');
    container.innerHTML = '';

    const prioridades = {
        'BAJA': { label: 'Baja', color: '#10b981' },
        'MEDIA': { label: 'Media', color: '#3b82f6' },
        'ALTA': { label: 'Alta', color: '#f59e0b' },
        'URGENTE': { label: 'Urgente', color: '#ef4444' }
    };

    Object.entries(prioridades).forEach(([prioridad, info]) => {
        const count = porPrioridad[prioridad] || 0;
        const porcentaje = total > 0 ? (count / total * 100).toFixed(1) : 0;

        const item = document.createElement('div');
        item.className = 'chart-item';
        item.innerHTML = `
            <div>
                <div class="chart-item-label">${info.label}</div>
                <div class="chart-bar">
                    <div class="chart-bar-fill" style="width: ${porcentaje}%; background: ${info.color};"></div>
                </div>
            </div>
            <div class="chart-item-value">${count}</div>
        `;
        container.appendChild(item);
    });
}

// Hacer funciones disponibles globalmente para onclick
window.editarTarea = editarTarea;
window.confirmarEliminar = confirmarEliminar;
window.allowDrop = allowDrop;
window.drop = drop;

