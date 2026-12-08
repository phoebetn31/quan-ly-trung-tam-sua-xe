document.addEventListener('DOMContentLoaded', () => {
  const data = new Map(Array.from(document.querySelectorAll('#tkRoleData > div'), el => [el.dataset.role, el]));
  function showRole(target, id) {
    target.replaceChildren();
    const role = data.get(id);
    if (role) target.append(...Array.from(role.children, el => el.cloneNode(true)));
    else target.textContent = 'Chọn vai trò để xem quyền.';
  }
  document.querySelectorAll('.tk-role-select').forEach(select => {
    const preview = select.closest('.modal').querySelector('.tk-role-preview');
    select.addEventListener('change', () => showRole(preview, select.value));
  });
  const edit = document.getElementById('tkEdit');
  edit.addEventListener('show.bs.modal', event => {
    const trigger = event.relatedTarget;
    if (!trigger) { event.preventDefault(); return; }
    const d = trigger.dataset, form = edit.querySelector('form');
    form.reset(); form.action = d.action;
    const fields = {hoTen:d.name, soDienThoai:d.phone, email:d.email, tenDangNhap:d.user};
    Object.entries(fields).forEach(([key,value]) => { form.elements.namedItem(key).value = value || ''; });
    const select = form.querySelector('.tk-role-select'), hidden = form.querySelector('.tk-role-hidden');
    select.value = d.role; select.disabled = d.self === '1'; hidden.disabled = !select.disabled; hidden.value = d.role;
    showRole(edit.querySelector('.tk-role-preview'), d.role);
  });
  document.getElementById('tkRoles').addEventListener('show.bs.modal', event => {
    showRole(event.currentTarget.querySelector('.tk-role-preview'), event.relatedTarget?.dataset.role);
  });
  document.querySelectorAll('.tk-status-form').forEach(form => form.addEventListener('submit', event => {
    if (!window.confirm('Xác nhận thay đổi trạng thái tài khoản?')) event.preventDefault();
  }));
});
