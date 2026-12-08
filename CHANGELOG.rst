===========================
vmware.vmware Release Notes
===========================

.. contents:: Topics

v2.14.0
=======

Minor Changes
-------------

- vm_apply_customization - Add option ``windows_sysprep_text`` to apply a complete Windows Sysprep answer file (``vim.vm.customization.SysprepText``). This covers settings the structured ``windows_sysprep`` options cannot express, and replaces the ``sysprep_xml`` option of the removed ``vmware.vmware_rest.vcenter_vm_guest_customization`` module (https://github.com/ansible-collections/vmware.vmware/issues/454).

Bugfixes
--------

- esxi_host - Fix check mode support. Previously, the module would add, remove, or move ESXi hosts even when run in check mode (https://github.com/ansible-collections/vmware.vmware/issues/459).

v2.13.0
=======

Minor Changes
-------------

- vm_info - Add option gather_compute_objects to collect cluster, resource pool, and ESXI host IDs
- vm_info - Add option gather_location_objects to collect datacenter and folder IDs
- vm_info - Dramatically improve execution time when gathering info about VMs. Add additional option to skip identity API calls, further improving performance.
- vm_powerstate - Make the datacenter parameter optional, since it is not used in most cases

Bugfixes
--------

- Add folder_info module to vmware module defaults group.

v2.12.0
=======

Minor Changes
-------------

- event_query - the contract test now also asserts that ``name`` is derivable from the ``canonical_facts`` identity values, and that each query emits a stream of objects rather than collecting them into an array. The controller calls ``.get('canonical_facts')`` on every jq output, so an array output raises ``AttributeError`` outside the handler that catches jq errors (https://github.com/ansible-collections/vmware.vmware/pull/427).
- event_query - the contract test now compiles every expression with ``jq``. Every other check in that file reads the query as text, so all of them pass on an expression that cannot run. The controller compiles the expression outside the error handling that guards evaluation, so a query that does not compile discards every indirect node audit record for the whole job - including the records of every other collection in it.
- vm_portgroup_info - Add common vm search parameters to module (moid, folder, datacenter, etc).

Bugfixes
--------

- event_query - every query emitted a vSphere display name as the top-level ``name``. ``IndirectManagedNodeAudit`` declares ``unique_together = [('name', 'job')]`` and the controller creates all of a job's records in one transaction, so two objects that deduplicate apart on ``canonical_facts`` but share a display name raise ``IntegrityError``. That rolls back the transaction and discards every audit record for the job, not just the colliding pair, and reverts ``event_queries_processed`` with it, so the fallback task re-picks the job and fails identically until it ages out. A vSphere name is only unique within its parent folder, so two VMs called ``web01`` in two folders, or a VM and a template of the same name, were enough to trigger it. ``name`` is now the moid or uuid and the display name moved to ``facts.name`` (https://github.com/ansible-collections/vmware.vmware/pull/427).
- inventory plugins - Fix bug where instead of collecting all properties, only required properties were collected
- vm_info - Display warning message when vm is deleted or moved while gathering info instead of raising an exception (Fixes https://github.com/ansible-collections/vmware.vmware/issues/419)
- vm_portgroup_info - Fix module failure when DVS portgroups had NSX or unusual setups (causing mismatching IDs). Module should now be able to resolve all portgroups.

v2.11.0
=======

Minor Changes
-------------

- esxi_hosts inventory - add ``gather_path`` option (default ``true``) with the same semantics as the vms inventory plugin (https://github.com/ansible-collections/vmware.vmware/pull/XXX).
- esxi_hosts inventory - same bulk tag-fetching optimisation as the vms plugin, using C(get_tags_for_host_moids_bulk) with object type C(HostSystem) (https://github.com/ansible-collections/vmware.vmware/pull/XXX).
- event_query - added ``tests/unit/extensions/audit/test_event_query_contract.py``, which asserts the constraints the controller imposes on this file (https://github.com/ansible-collections/vmware.vmware/pull/414).
- event_query - removed the entries for ``folder_template_from_vm``, ``license_info``, ``vm_portgroup_info``, ``vcsa_settings``, ``vcsa_backup_schedule`` and ``vcsa_backup_schedule_info``. None of these modules returns an identifier that can distinguish one node from another, so none of them could report a node regardless of the query used (https://github.com/ansible-collections/vmware.vmware/pull/414).
- folder_info - Added module to collect information about folders in vSphere
- vms inventory - add ``gather_path`` option (default ``true``) to omit the C(path) host variable when it is not needed. Path computation traverses the parent folder chain via pyVmomi lazy loading, which issues one synchronous vCenter RPC per folder level per object; setting ``gather_path`` to ``false`` saves roughly 1-2 seconds per object on a local network connection (https://github.com/ansible-collections/vmware.vmware/pull/XXX).
- vms inventory - fetch tags for all VMs in a single REST call using C(list_attached_tags_on_objects) instead of one call per VM. Resolves each unique tag object exactly once. Replaces the two-loop structure with a single loop over a materialised source list, satisfying the constraint that C(initialize_rest_client) must be called before iteration (https://github.com/ansible-collections/vmware.vmware/pull/XXX).

Bugfixes
--------

- event_query - ``deploy_content_library_ovf``, ``deploy_content_library_template`` and ``deploy_folder_template`` report a virtual machine, but were labelled ``content_library`` and ``folder`` (https://github.com/ansible-collections/vmware.vmware/pull/414).
- event_query - ``esxi_maintenance_mode``, ``import_content_library_ovf``, ``import_content_library_iso``, ``cluster_info``, ``tags``, ``tag_categories`` and ``vm_list_group_by_clusters_info`` read their identifier from a path the module does not populate, so ``canonical_facts`` held a null under that key. The controller cannot hash null and silently drops such records, so these modules never reported a node (https://github.com/ansible-collections/vmware.vmware/pull/414).
- event_query - ``vm``, ``license_info`` and ``tag_associations`` read a key whose value is not an object (a bool, and two lists of strings), which raises a jq error. The controller catches jq errors at the event level, so each of these discarded the audit records of every other module in the same event, not just its own (https://github.com/ansible-collections/vmware.vmware/pull/414).
- event_query - the module's own name was part of ``canonical_facts``, which is the only key the controller deduplicates on. One virtual machine touched by ``vm``, ``vm_powerstate``, ``vm_snapshot`` and the other VM modules was therefore counted as a separate node per module. The module name moved to ``facts`` (https://github.com/ansible-collections/vmware.vmware/pull/414).
- inventory plugins - warn when an object cannot be found mid execution instead of throwing an error (fixes https://github.com/ansible-collections/vmware.vmware/issues/419)
- vm - Add check mode support so create, update, and delete operations report the change without modifying the VM.

v2.10.0
=======

Minor Changes
-------------

- esxi_service - add module to manage the state and startup policy of services on an ESXi host (migrated from community.vmware.vmware_host_service_manager) (https://github.com/ansible-collections/vmware.vmware/pull/396).
- esxi_service_info - add module to gather information about the services on an ESXi host or every host in a cluster (migrated from community.vmware.vmware_host_service_info) (https://github.com/ansible-collections/vmware.vmware/pull/396).
- guest_info - renamed to ``vm_info``. A redirect was added so ``vmware.vmware.guest_info`` continues to work
- vcenter_event_manager - Create EDA plugin for events in vCenter Event Manager
- vm_custom_attributes - add module to manage custom attributes for the given virtual machine (https://github.com/ansible-collections/vmware.vmware/pull/381).
- vm_info - Add ``vms`` output key to mirror ``guests`` for consistency
- vm_snapshot - Add relevant parent and child snapshot IDs to the returned snapshot value.
- vm_snapshot_info - Add module to gather information about snapshots and the snapshot tree.

Bugfixes
--------

- folder - Add check mode support for create and delete operations (https://github.com/ansible-collections/vmware.vmware/issues/387).
- import_content_library_iso - Fix OOM error when uploading large local ISO files by streaming the file instead of loading it into memory (https://github.com/ansible-collections/vmware.vmware/issues/385).
- key_provider_native - Fix an ``AttributeError`` when gathering the default KMS cluster and no default cluster is configured.
- vm_powerstate - only attempt to answer VM questions when a question is actually pending. Previously, supplying the question_answers parameter while no question had appeared yet caused the module to error out before it could wait for and answer the question, leaving the VM stuck. Fixes https://github.com/ansible-collections/vmware.vmware/issues/224
- vm_powerstate - read the authoritative live C(runtime.powerState) instead of the lazily-updated C(summary.runtime.powerState) so the module reliably waits for the VM to reach the powered off state when using the shutdown-guest state. Fixes https://github.com/ansible-collections/vmware.vmware/issues/224
- vm_snapshot - fix snapshot lookup so entire snapshot tree is accessible, and not just the first branch.
- vm_snapshot - remove empty string default for the description field. Descriptions will only be updated if you specify one. Fixes https://github.com/ansible-collections/vmware.vmware/issues/395

New Modules
-----------

- vmware.vmware.esxi_info - Gathers information about one or more ESXi hosts
- vmware.vmware.esxi_powerstate - Manages power states of ESXi hosts in vCenter
- vmware.vmware.esxi_service - Manage the state and startup policy of a service on an ESXi host
- vmware.vmware.esxi_service_info - Gather information about the services on an ESXi host

v2.9.0
======

Minor Changes
-------------

- cluster_drs_vm_overrides - add module to manage DRS VM override settings on vSphere clusters
- cluster_drs_vm_overrides_info - add module to gather DRS VM override settings for a cluster
- cluster_ha_vm_overrides - add module to manage HA VM override settings on vSphere clusters
- cluster_ha_vm_overrides_info - add module to gather HA VM override settings for a cluster
- inventory plugins - Improve how properties are gathered to decrease execution time (https://github.com/ansible-collections/vmware.vmware/issues/318).
- key_provider_info - add module to gather information about key providers in vCenter
- key_provider_native - add module to manage native key providers in vCenter
- key_provider_standard - add module to manage standard key providers and KMS servers in vCenter
- vm - Add enable_vtpm parameter to enable or disable virtual Trusted Platform Module (vTPM) on virtual machines.
- vm_snapshot - Add a timeout parameter to define how long the module will wait for the task to finish (https://github.com/ansible-collections/vmware.vmware/issues/361).

Bugfixes
--------

- inventory plugins - Fix a bug where the customValue property was always gathered, even when not requested
- module_utils/vmware_rest_client - correct python syntax and proxy url syntax.
- tag_associations - Fix error when using the object_name parameter to lookup an object Fixes - https://github.com/ansible-collections/vmware.vmware/issues/315
- vm - Fix incorrect parameter name in error when neither datastore nor datastore_cluster is provided for VM creation. Follow-up to https://github.com/ansible-collections/vmware.vmware/issues/334.
- vm - Fix issue where datastore was always a required parameter for creating new vms. Fixes https://github.com/ansible-collections/vmware.vmware/issues/334
- vm - correct O(delete_from_inventory) documentation for C(state=absent) to match module behavior. Fixes https://github.com/ansible-collections/vmware.vmware/issues/322
- vm_snapshot_revert - search the snapshot tree fully to find a matching snapshot Fixes https://github.com/ansible-collections/vmware.vmware/issues/330

v2.8.0
======

Release Summary
---------------

This is the minor release of the ``vmware.vmware`` collection.
This changelog contains all changes to the modules and plugins in this collection
that have been made after the previous release.

Minor Changes
-------------

- cluster_ha - Add value to allow disabling admission control policy Fixes https://github.com/ansible-collections/vmware.vmware/issues/227
- vm - Add the ability to set the annotation of a VM. Fixes https://github.com/ansible-collections/vmware.vmware/issues/310
- vm_list_group_by_clusters_info - Add the ability to use the absolute path for the group name. This can be used to avoid group name collisions. Fixes https://github.com/ansible-collections/vmware.vmware/issues/297
- vms - Add setting to disable population of ansible_host to the inventory Fixes https://github.com/ansible-collections/vmware.vmware/pull/317

Bugfixes
--------

- cluster_info - When a user does not specify a cluster name, the module will now search recursively for clusters in the datacenter. Fixes https://github.com/ansible-collections/vmware.vmware/issues/303
- cluster_info - When a user specifies a datacenter name, the module will now fail if that datacenter is not found instead of silently continuing. Fixes https://github.com/ansible-collections/vmware.vmware/issues/303
- inventory plugins - fix handling of encrypted strings in inventory plugin username and password options for ansible-core<=2.19 fixes https://github.com/ansible-collections/vmware.vmware/issues/304

v2.7.0
======

Minor Changes
-------------

- Add module vm_snapshot_revert to revert a virtual machine to a snapshot. Fixes https://github.com/ansible-collections/vmware.vmware/issues/281

Bugfixes
--------

- deploy_folder_template - Fixed issue where the vm folder was being cached in the placement service, causing the module to skip the template folder lookup and fail. Fixes https://github.com/ansible-collections/vmware.vmware/issues/292
- import_content_library_ovf - Fixed issue where OVFs with .nvram files failed to import Fixes https://github.com/ansible-collections/vmware.vmware/issues/257
- vm - Fixed issue where error handling failed when state is absent
- vm - Remove check that prevents memory from being decreased regardless of power state. Fixes https://github.com/ansible-collections/vmware.vmware/issues/298
- vm_apply_customization - Fixed issue where the product ID, user name, and user org name were required by the API but not by the module

v2.6.0
======

Minor Changes
-------------

- esxi_hosts - Added option to rename reserved variables to avoid potential conflicts with ansible-core and resolve warnings. fixes https://github.com/ansible-collections/vmware.vmware/issues/273
- module_deploy_vm_base - Removed redundant code by using new vm placement service methods in deploy modules
- vm_apply_customization - Added module to apply different customization specs to a VM
- vms - Added option to rename reserved variables to avoid potential conflicts with ansible-core and resolve warnings. fixes https://github.com/ansible-collections/vmware.vmware/issues/273

Bugfixes
--------

- Updated common VM deployment module docs to mention that name or MOID can be used for the resource pool, cluster, datastore, and datastore cluster parameters. This allows users to work around issues where the name is not unique. Fixes https://github.com/ansible-collections/vmware.vmware/issues/239
- deploy_content_library_ovf - Remove invalid storage provisioning option 'eagerzeroedthick' from module's argument spec. (Fixes https://github.com/ansible-collections/vmware.vmware/issues/278)

v2.5.0
======

Major Changes
-------------

- Replace ``ansible.module_utils._text`` (https://github.com/ansible-collections/vmware.vmware/issues/268).
- Replace ``ansible.module_utils.common._collections_compat`` (https://github.com/ansible-collections/vmware.vmware/issues/271).

Minor Changes
-------------

- content_library_item_info - Add item storage information to item result
- vm - Add module to manage virtual machines

Bugfixes
--------

- Fix issue where modules that used the proxy_host and proxy_port arguments were ignoring these arguments when initializing clients. (https://github.com/ansible-collections/vmware.vmware/issues/259)

v2.4.0
======

Minor Changes
-------------

- Add module for importing iso images to content library.
- Remove six imports from _facts.py and _vsphere_tasks.py due to new sanity rules. Python 2 (already not supported) will fail to execute these files.
- tag_associations - Add module to manage tag associations with objects
- tag_categories - Add module to manage tag categories
- tags - Add module to manage tags
- vms - Add option to inventory plugin to gather cluster and ESXi host name for VMs. (Fixes https://github.com/ansible-collections/vmware.vmware/issues/215)

Bugfixes
--------

- Drop incorrect requirement on aiohttp (https://github.com/ansible-collections/vmware.vmware/pull/230).
- cluster_ha - Fix admission control policy not being updated when ac is disabled
- content_template - Fix typo in code for check mode that tried to access a module param which doesn't exist.
- import_content_library_ovf - Fix large file import by using requests instead of open_url. Requests allows for streaming uploads, instead of reading the entire file into memory. (Fixes https://github.com/ansible-collections/vmware.vmware/issues/220)
- vm_powerstate - Ensure timeout option also applies to the shutdown-guest state

v2.3.0
======

Minor Changes
-------------

- add folder_paths_are_absolute option to all modules that support folder paths, allowing users to specify if folder paths are absolute and override the default behavior of intelligently determining if the path is absolute or relative. (https://github.com/ansible-collections/vmware.vmware/issues/202)
- vcsa_settings - Add always_update_password parameter to proxy settings, which can be used to control if the password should be updated.

Bugfixes
--------

- vcsa_settings - Fix bug where proxy settings cannot be disabled, even if enabled is set to false. (https://github.com/ansible-collections/vmware.vmware/issues/207)

v2.2.0
======

Minor Changes
-------------

- Fixed ansible-lint errors in examples.
- cluster_ha - Add module required_by rules for admission control arguments that are mentioned in the docs (https://github.com/ansible-collections/vmware.vmware/issues/201)
- cluster_ha - admission_control_failover_level can now always be managed by the user's inputs, and the default value for dedicated_host policy type is the number of dedicated failover hosts (https://github.com/ansible-collections/vmware.vmware/issues/201)

Bugfixes
--------

- content_template - Fix error when creating template from VM and not specifying certain non-critical placement options
- content_template - Replace non-existent method used when handling api errors
- pyvmomi - Replace deprecated JSON encoder with new one from pyvmomi package (https://github.com/vmware/pyvmomi/blob/e6cc09f32593d263b9ea0b611596a2c505786c6b/CHANGELOG.md?plain=1#L72)

v2.1.0
======

Minor Changes
-------------

- moid_from_path - Add lookup plugins to get an objects MOID (https://github.com/ansible-collections/vmware.vmware/issues/191)

Bugfixes
--------

- Make integration tests compatible with ansible-core 2.19 (https://github.com/ansible-collections/vmware.vmware/issues/194)
- cluster_drs - Fix error when non-string advanced settings are applied (https://github.com/ansible-collections/vmware.vmware/issues/190)
- cluster_ha - Fix error when non-string advanced settings are applied (https://github.com/ansible-collections/vmware.vmware/issues/190)
- tests/integration/vmware_folder_template_from_vm - Fix tests for 2.19

v2.0.1
======

Bugfixes
--------

- cluster_ha - fix typo that causes PDL response mode 'restart' to throw an error
- deploy_* - Fix issue where datastore was expected even though it is optional
- deploy_content_library_ovf - fix error when deploying from a datastore cluster by simplifying the ds selection process
- inventory plugins - fix issue where cache did not work (https://github.com/ansible-collections/vmware.vmware/issues/175)

v2.0.0
======

Major Changes
-------------

- cluster modules - Add identifying information about the cluster managed to the output of cluster modules
- folder_paths - Throw an error when a relative folder path is provided and the datacenter name is not provided
- module_utils/argument_spec - make argument specs public so other collections can use them https://github.com/ansible-collections/vmware.vmware/issues/144
- module_utils/clients - make client utils public so other collections can use them https://github.com/ansible-collections/vmware.vmware/issues/144
- update query file to include cluster module queries

Minor Changes
-------------

- Warn the user when more than one host has the same name in the inventory plugins. Throw an error if strict is true
- content_template - Added more options to search for the source VM like uuid and moid. Also made argument validation more accurate
- guest_info - Allow user to specify folder path to help select the VM to query
- rename private module_utils to drop the redundant vmware prefix
- vcsa_backup_schedule - Add module to manage the vCenter backup schedule
- vcsa_backup_schedule_info - Add module to gather info about the vCenter backup schedules
- vm_advanced_settings - Add module to manage the advanced settings on a VM
- vm_powerstate - Add better error message when scheduling a power state task in the past
- vm_snapshot - migrate vmware_guest_snapshot module from community to here
- vms inventory - Fixed issue where a user could accidentally not collect a required parameter, config.guestId

Breaking Changes / Porting Guide
--------------------------------

- drop support for ansible 2.15 since it is EOL https://github.com/ansible-collections/vmware.vmware/issues/103
- updated minimum pyVmomi version to 8.0.3.0.1 https://github.com/ansible-collections/vmware.vmware/issues/56

Removed Features (previously deprecated)
----------------------------------------

- vm_list_group_by_clusters - Tombstone module in favor of vmware.vmware.vm_list_group_by_clusters_info

Bugfixes
--------

- cluster_ha - Fix exception when cluster ha module checks for differences with VM monitoring configs
- fix method to lookup datastore clusters by name or moid https://github.com/ansible-collections/vmware.vmware/issues/152
- vm_snapshot - Make sure snapshot output is always included if state is present

v1.11.0
=======

Minor Changes
-------------

- _module_pyvmomi_base - Make sure to use the folder param when searching for VMs based on other common params in get_vms_using_params
- added vm_resource_info module to collect cpu/memory facts about vms
- clients/_pyvmomi - adds explicit init params instead of using dict
- clients/_rest - adds explicit init params instead of using dict
- esxi_hosts - Add inventory host filtering based on jinja statements
- esxi_hosts inventory - include moid property in output always
- pyvmomi - update object search by name method to use propertycollector, which speeds up results significantly
- upload_content_library_ovf - Add module to upload an ovf/ova to a content library
- vm_powerstate - migrate vmware_guest_powerstate module from community to here
- vms - Add inventory host filtering based on jinja statements
- vms inventory - include moid property in output always

Bugfixes
--------

- vms inventory - fix handling of VMs within VApps

v1.10.1
=======

Bugfixes
--------

- folder - replaced non-existent 'storage' type with 'datastore' type
- module_deploy_vm_base - fix attribute error when deploying to a resource pool

v1.10.0
=======

Minor Changes
-------------

- cluster_ha - migrate the vmware_cluster_ha module from community to here
- deploy_content_library_ovf - migrate the vmware_content_deploy_ovf_template module from community to here
- deploy_content_library_ovf - update parameters to be consistent with other deploy modules
- deploy_content_library_template - migrate the vmware_content_deploy_template module from community to here
- deploy_content_library_template - update parameters to be consistent with other deploy modules
- deploy_folder_template - add module to deploy a vm from a template in a vsphere folder
- esxi_connection - migrate the vmware_host module from community to here
- esxi_host - migrate the vmware_host module from community to here
- folder - migrate vmware_folder module from community to here
- local_content_library - migrate the vmware_content_library_manager module from community to here
- subscribed_content_library - migrate the vmware_content_library_manager module from community to here

v1.9.0
======

Minor Changes
-------------

- esxi_maintenance_mode - migrate esxi maintenance module from community
- info - Made vm_name variable required only when state is set to present in content_template module
- pyvmomi module base - refactor class to use the pyvmomi shared client util class as a base
- rest module base - refactor class to use the rest shared client util class as a base
- vms - added vms inventory plugin. consolidated shared docs/code with esxi hosts inventory plugin

Bugfixes
--------

- client utils - Fixed error message when required library could not be imported

v1.8.0
======

Minor Changes
-------------

- _vmware - standardize getter method names and documentation
- argument specs - Remove redundant argument specs. Update pyvmomi modules to use new consolidated spec
- content_template - Fix bad reference of library variable that was refactored to library_id
- doc fragments - Remove redundant fragments. Update pyvmomi modules to use new consolidated docs
- esxi_host - Added inventory plugin to gather info about ESXi hosts

v1.7.1
======

Bugfixes
--------

- content_library_item_info - Library name and ID are ignored if item ID is provided so updated docs and arg parse rules to reflect this

v1.7.0
======

Minor Changes
-------------

- cluster_info - Migrate cluster_info module from the community.vmware collection to here
- content_library_item_info - Migrate content_library_item_info module from the vmware.vmware_rest collection to here

v1.6.0
======

Minor Changes
-------------

- cluster_dpm - Migrated module from community.vmware to configure DPM in a vCenter cluster
- cluster_drs_recommendations - Migrated module from community.vmware to apply any DRS recommendations the vCenter cluster may have

Bugfixes
--------

- Fix typos in all module documentation and README
- cluster_drs - fixed backwards vMotion rate (input 1 set rate to 5 in vCenter) (https://github.com/ansible-collections/vmware.vmware/issues/68)

v1.5.0
======

Minor Changes
-------------

- Add action group (https://github.com/ansible-collections/vmware.vmware/pull/59).
- cluster - Added cluster module, which is meant to succeed the community.vmware.vmware_cluster module (https://github.com/ansible-collections/vmware.vmware/pull/60).
- cluster_vcls - Added module to manage vCLS settings, based on community.vmware.vmware_cluster_vcls (https://github.com/ansible-collections/vmware.vmware/pull/61).
- folder_template_from_vm - Use a more robust method when waiting for tasks to complete to improve accuracy (https://github.com/ansible-collections/vmware.vmware/pull/64).

Bugfixes
--------

- README - Fix typos in README (https://github.com/ansible-collections/vmware.vmware/pull/66).

v1.4.0
======

Minor Changes
-------------

- cluster_drs - added cluster_drs module to manage DRS settings in vcenter
- folder_template_from_vm - add module and tests to create a template from an existing VM in vcenter and store the template in a folder
- guest_info - migrated functionality from community vmware_guest_info and vmware_vm_info into guest_info. Changes are backwards compatible but legacy outputs are deprecated
- module_utils/vmware_tasks - added shared utils to monitor long running tasks in vcenter
- module_utils/vmware_type_utils - added shared utils for validating, transforming, and comparing vcenter settings with python variables
- vm_portgroup_info - add module to get all the portgroups that associated with VMs

Bugfixes
--------

- _vmware_facts - fixed typo in hw_interfaces fact key and added missing annotation fact key and value
- _vmware_folder_paths - fixed issue where resolved folder paths incorrectly included a leading slash
- guest_info - added more optional attributes to the example
- module_utils/vmware_rest_client - rename get_vm_by_name method as there is same signature already

New Modules
-----------

- vmware.vmware.vm_portgroup_info - Returns information about the portgroups of virtual machines

v1.3.0
======

Minor Changes
-------------

- content_template - Add new module to manage templates in content library
- vm_list_group_by_clusters_info - Add the appropriate returned value for the deprecated module ``vm_list_group_by_clusters``

v1.2.0
======

Minor Changes
-------------

- Clarify pyVmomi requirement (https://github.com/ansible-collections/vmware.vmware/pull/15).
- vcsa_settings - Add new module to configure VCSA settings

Deprecated Features
-------------------

- vm_list_group_by_clusters - deprecate the module since it was renamed to ``vm_list_group_by_clusters_info``

Bugfixes
--------

- guest_info - Fixed bugs that caused module failure when specifying the guest_name attribute

v1.1.0
======

Minor Changes
-------------

- Added module vm_list_group_by_clusters

v1.0.0
======

Release Summary
---------------

Initial release 1.0.0

Major Changes
-------------

- Added module appliance_info
- Added module guest_info
- Added module license_info
- Release 1.0.0
