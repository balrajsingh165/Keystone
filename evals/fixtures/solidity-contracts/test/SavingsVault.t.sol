// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.28;

import {Test} from "forge-std/Test.sol";
import {ERC20Mock} from "@openzeppelin/contracts/mocks/token/ERC20Mock.sol";
import {SavingsVault} from "../src/SavingsVault.sol";

/// @title SavingsVaultTest
/// @notice Deposit tests for the savings vault.
contract SavingsVaultTest is Test {
    SavingsVault private vault;
    ERC20Mock private token;
    address private saver = makeAddr("saver");

    /// @notice Funds the saver and approves the vault.
    function setUp() public {
        token = new ERC20Mock();
        vault = new SavingsVault(token);
        token.mint(saver, 100e18);
        vm.prank(saver);
        token.approve(address(vault), type(uint256).max);
    }

    /// @notice A deposit credits the saver.
    function test_depositCreditsSaver() public {
        vm.prank(saver);
        vault.deposit(40e18);
        assertEq(vault.balanceOf(saver), 40e18);
    }
}
